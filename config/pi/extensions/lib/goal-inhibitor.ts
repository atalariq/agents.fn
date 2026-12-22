import { spawn } from "node:child_process";

// The pipe closes when Pi exits, including an unexpected exit, releasing the lock.
export function createGoalInhibitor(notify: (message: string) => void, start = spawn, platform = process.platform) {
	let child: ReturnType<typeof spawn> | undefined;
	return {
		acquire() {
			if (child || platform !== "linux") return;
			let current: ReturnType<typeof spawn>;
			try {
				current = start("systemd-inhibit", ["--what=sleep", "--who=pi-goal-loop", "--why=Pi goal is running", "--mode=block", "sh", "-c", "read line"], { stdio: ["pipe", "ignore", "pipe"] });
			} catch (err) {
				notify(`Goal sleep inhibitor failed: ${err instanceof Error ? err.message : String(err)}`);
				return;
			}
			child = current;
			let error = "";
			current.stderr?.on("data", (data) => { error = (error + String(data)).slice(0, 1024); });
			current.on("error", (err) => {
				if (child !== current) return;
				child = undefined;
				notify(`Goal sleep inhibitor failed: ${err.message}`);
			});
			current.on("exit", (code, signal) => {
				if (child !== current) return;
				child = undefined;
				notify(`Goal sleep inhibitor stopped (${signal ?? code}): ${error.trim() || "check systemd-inhibit"}`);
			});
		},
		release() {
			const current = child;
			child = undefined;
			current?.stdin?.end();
		},
	};
}
