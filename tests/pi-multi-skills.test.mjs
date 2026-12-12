import assert from "node:assert/strict";
import { mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import multiSkills from "../config/pi/extensions/multi-skills.ts";

async function setup(t) {
  const baseDir = await mkdtemp(join(tmpdir(), "pi-multi-skills-"));
  t.after(() => rm(baseDir, { recursive: true, force: true }));
  const skills = await Promise.all(["plan", "review"].map(async (name) => {
    const filePath = join(baseDir, `${name}.md`);
    await writeFile(filePath, `---\r\nname: ${name}\r\n---\r\nBody of ${name}.\r\n`);
    return { name, filePath, baseDir, description: name, disableModelInvocation: name === "review" };
  }));
  const hooks = new Map();
  const commands = new Map();
  const notices = [];
  const ctx = {
    mode: "rpc",
    getSystemPromptOptions: () => ({ skills }),
    ui: { notify: (...args) => notices.push(args) },
  };
  multiSkills({
    on: (name, hook) => hooks.set(name, hook),
    registerCommand: (name, cmd) => commands.set(name, cmd),
    getCommands: () => skills.map(({ name, filePath, description }) => ({
      name: `skill:${name}`, source: "skill", sourceInfo: { path: filePath }, description,
    })),
  });
  return {
    skills, hooks, ctx, notices,
    input: (text, source = "rpc", images) => hooks.get("input")({ text, source, images }, ctx),
    command: (args) => commands.get("skills").handler(args, ctx),
  };
}

test("loads trusted skills once in prompt order without discarding arguments or images", async (t) => {
  const { input } = await setup(t);
  const prompt = "/skill:review cek café lalu $plan tulis spec; $review cek ulang";
  const images = [{ type: "image", mimeType: "image/png", data: "AA==" }];
  const result = await input(prompt, "rpc", images);
  assert.equal(result.action, "transform");
  assert.deepEqual(result.images, images);
  assert.equal(result.text.match(/<skill name="([^"]+)"/)?.[1], "review, plan");
  assert.equal(result.text.match(/<\/skill>/g).length, 1);
  assert.match(result.text, /Body of review\.[\s\S]*Body of plan\./);
  assert.doesNotMatch(result.text, /name: review/);
  assert.ok(result.text.endsWith(prompt));
});

test("ignores code, escaped markers, unknowns, URL paths and extension input", async (t) => {
  const { input } = await setup(t);
  const prompt = ["`$plan` and \\$review; https://example.test/skill:plan $missing", "````md", "```", "$plan", "````", "~~~", "/skill:review", "~~~"].join("\n");
  assert.equal(await input(prompt), undefined);
  assert.equal(await input("$plan", "extension"), undefined);
  assert.equal((await input(`${prompt}\nNow $plan`)).action, "transform");
});

test("hide/show affects only the skill inventory for the active session", async (t) => {
  const { command, hooks, ctx, skills, input, notices } = await setup(t);
  const visible = () => {
    const event = { systemPromptOptions: ctx.getSystemPromptOptions() };
    hooks.get("before_agent_start")(event);
    return event.systemPromptOptions.skills.map(({ name }) => name);
  };
  await command("hide plan missing");
  assert.equal(notices.at(-1)[1], "warning");
  assert.deepEqual(visible(), ["plan", "review"]);
  await command("hide plan");
  assert.deepEqual(visible(), ["review"]);
  assert.equal((await input("$plan")).action, "transform");
  assert.equal(skills.length, 2);
  await command("show plan");
  assert.deepEqual(visible(), ["plan", "review"]);
  await command("hide plan");
  hooks.get("session_start")({}, ctx);
  assert.deepEqual(visible(), ["plan", "review"]);
});

test("does not send an incomplete invocation when a skill file is missing", async (t) => {
  const { input, notices, skills } = await setup(t);
  await rm(skills[1].filePath);
  assert.deepEqual(await input("$plan $review"), { action: "handled" });
  assert.equal(notices.at(-1)[1], "error");
});
