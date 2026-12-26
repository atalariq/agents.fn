#!/usr/bin/env node
// Migrate an existing standalone Pi profile from the retired package loadout.
// Only removes retired package names and merges the packaged defaults; every
// other setting, custom package and changelog entry stays untouched.
import { readFileSync, renameSync, unlinkSync, writeFileSync } from "node:fs";

const [targetPath, defaultsPath] = process.argv.slice(2);
if (!targetPath || !defaultsPath) process.exit(2);

const RETIRED = ["pi-warden", "pi-btw", "pi-away", "pi-goal-loop", "pi-next-prompt", "pi-tasklist", "pi-declutter", "pi-zentui", "@gotgenes/pi-session-tools", "@narumitw/pi-analytics"];
function isRetired(value) {
	if (typeof value !== "string") return false;
	const match = /^(?:npm:)?((?:@[^/@\s]+\/)?[^/@:\s]+)(?:@[^/@\s]+)?$/.exec(value);
	return match !== null && RETIRED.includes(match[1]);
}

let current;
try {
	current = JSON.parse(readFileSync(targetPath, "utf8"));
} catch {
	process.exit(0);
}
if (!current || typeof current !== "object" || Array.isArray(current)) process.exit(0);
if (!Array.isArray(current.packages)) process.exit(0);
if (!current.packages.some(isRetired)) process.exit(0);

const defaults = JSON.parse(readFileSync(defaultsPath, "utf8"));
const packages = current.packages.filter((entry) => !isRetired(entry));
for (const entry of defaults.packages ?? []) {
	if (!packages.includes(entry)) packages.push(entry);
}
const versions = { ...(current.extensionChangelogVersions ?? {}) };
for (const key of Object.keys(versions)) {
	if (isRetired(key)) delete versions[key];
}
Object.assign(versions, defaults.extensionChangelogVersions ?? {});
current.packages = packages;
current.extensionChangelogVersions = versions;

const temporaryPath = `${targetPath}.migrate-${process.pid}.tmp`;
try {
	writeFileSync(temporaryPath, `${JSON.stringify(current, null, 2)}\n`, { mode: 0o600 });
	renameSync(temporaryPath, targetPath);
} catch (error) {
	try { unlinkSync(temporaryPath); } catch {}
	throw error;
}
