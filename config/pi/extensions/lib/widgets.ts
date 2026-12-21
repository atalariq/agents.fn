// Widget ordering shared by local extensions that place status lines above the editor.
// Pi appends a line each time setWidget is called, so re-setting a lower line would move it
// below lines owned by other extensions. Keep one shared order on the ui object.

export const WIDGET_ORDER = [
	"pi-polish-turn",
	"heads-up",
	"recap",
	"feedback",
	"subagents",
	"background-jobs",
	"goal",
	"tasklist",
] as const;

export type OrderedWidgetKey = (typeof WIDGET_ORDER)[number];
export type WidgetFactory = (tui: unknown, theme: unknown) => unknown;

export interface WidgetHost {
	setWidget(key: string, content: unknown): void;
}

export function setWidgetInOrder(ui: WidgetHost, key: string, widget: WidgetFactory | undefined): void {
	const host = ui as WidgetHost & Record<PropertyKey, unknown>;
	const shown: Map<string, WidgetFactory> = ((host[Symbol.for("pi-extensions.widgets")] ??= new Map()) as Map<string, WidgetFactory>);
	if (widget) shown.set(key, widget);
	else shown.delete(key);
	ui.setWidget(key, widget);
	for (const below of WIDGET_ORDER.slice(WIDGET_ORDER.indexOf(key as OrderedWidgetKey) + 1)) {
		if (shown.has(below)) ui.setWidget(below, shown.get(below));
	}
}
