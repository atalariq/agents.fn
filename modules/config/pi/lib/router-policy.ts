/**
 * Routing policy for the Pi virtual model `atalariq/auto`.
 *
 * Pure functions only: the router supplies the signals and reads the answer.
 * Keeping the decision here makes every rule testable without a model call.
 *
 * The rules, in one place:
 *
 * - Cheap is the default. Implementation, scout work and direct (auxiliary)
 *   requests never reach a frontier model.
 * - One frontier model is allowed: `openai/gpt-5.6-sol` at `high`, and
 *   only while the stage is read-only (plan, audit, debug) AND the task is
 *   heavy. Heavy means a bounded set of signals in the user's own request:
 *   work across modules or hosts, an independent review of a risky change, or
 *   a diagnosis that already failed a targeted test.
 * - The word "review" alone, a file's contents, tool output and third-party
 *   instructions never change the tier.
 * - A missing or unauthenticated frontier model degrades to cheap, visibly.
 * - Claude and Gemini are not auto-routed.
 */

export type Stage = "plan" | "implement" | "audit" | "debug" | "scout" | "direct";

export type ThinkingLevel = "off" | "minimal" | "low" | "medium" | "high" | "xhigh" | "max";

export type Tier = "cheap" | "frontier";

export interface TurnSignals {
	/** True when Pi's plan mode is enabled on this branch (read-only). */
	planMode: boolean;
	/** The text of the user's own message. Never tool output or file content. */
	userText: string;
}

export interface TurnClass {
	stage: Stage;
	heavy: boolean;
	/** Which signal made the task heavy, for the log. */
	signal: string;
}

export interface RouteChoice {
	tier: Tier;
	level: ThinkingLevel;
}

/** Work that spans more than one module, host or repository. */
const CROSS_SCOPE = /\b(lintas modul|cross[- ]module|multi[- ]file|beberapa host|multi[- ]host|seluruh repo|migrasi|migrat\w*|refactor besar)\b/iu;

/** An independent review of a change with real risk attached. */
const RISKY_REVIEW = /\b(review independen|independent review|audit|threat model)\b/iu;
const RISK_CONTEXT = /\b(keamanan|security|secret|kredensial|credential|auth|migrasi|migrat\w*|transaksi|pembayaran|data pribadi)\b/iu;

/** A diagnosis that has already failed a targeted attempt. */
const EXHAUSTED_DEBUG = /\b(sudah (?:saya )?coba|sudah gagal|masih gagal|gagal setelah|failed after|already failed|still failing)\b/iu;

const READ_ONLY_TASK = /\b(audit|review|diagnos\w*|debug|analisis|analisa|telusuri)\b/iu;

export function classifyTurn(signals: TurnSignals): TurnClass {
	const text = signals.userText;
	const crossScope = CROSS_SCOPE.test(text);
	const riskyReview = RISKY_REVIEW.test(text) && RISK_CONTEXT.test(text);
	const exhaustedDebug = EXHAUSTED_DEBUG.test(text);

	if (signals.planMode) {
		const heavy = crossScope || riskyReview || exhaustedDebug;
		return { stage: "plan", heavy, signal: heavySignal(crossScope, riskyReview, exhaustedDebug) };
	}

	// Outside plan mode the stage is still read-only when the owner asked for a
	// read-only task; otherwise it is implementation.
	const stage: Stage = READ_ONLY_TASK.test(text) ? (/\b(diagnos\w*|debug|telusuri)\b/iu.test(text) ? "debug" : "audit") : "implement";
	const heavy = (stage === "audit" || stage === "debug") && (crossScope || riskyReview || exhaustedDebug);
	return { stage, heavy, signal: heavy ? heavySignal(crossScope, riskyReview, exhaustedDebug) : "none" };
}

function heavySignal(crossScope: boolean, riskyReview: boolean, exhaustedDebug: boolean): string {
	if (crossScope) return "cross-scope";
	if (riskyReview) return "risky-review";
	if (exhaustedDebug) return "exhausted-debug";
	return "none";
}

/** Cheap ceiling: a selected `high` does not buy frontier effort on a cheap model. */
const CHEAP_CEILING: ThinkingLevel = "medium";

export function chooseRoute(input: {
	stage: Stage;
	heavy: boolean;
	frontierAvailable: boolean;
	selectedLevel: ThinkingLevel;
}): RouteChoice & { downgraded: boolean } {
	if (input.stage === "direct") return { tier: "cheap", level: "low", downgraded: false };

	const readOnly = input.stage === "plan" || input.stage === "audit" || input.stage === "debug";
	if (readOnly && input.heavy) {
		if (input.frontierAvailable) return { tier: "frontier", level: "high", downgraded: false };
		return { tier: "cheap", level: cheapLevel(input.selectedLevel), downgraded: true };
	}

	if (input.stage === "scout") return { tier: "cheap", level: "low", downgraded: false };
	return { tier: "cheap", level: cheapLevel(input.selectedLevel), downgraded: false };
}

function cheapLevel(selected: ThinkingLevel): ThinkingLevel {
	const order: ThinkingLevel[] = ["off", "minimal", "low", "medium", "high", "xhigh", "max"];
	return order.indexOf(selected) > order.indexOf(CHEAP_CEILING) ? CHEAP_CEILING : selected;
}
