import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

const projectRoot = path.resolve(import.meta.dirname, "..");

const requiredFiles = [
  path.join(projectRoot, "src", "workspace", "ProjectsPage.tsx"),
  path.join(projectRoot, "src", "workspace", "ManualPage.tsx"),
  path.join(projectRoot, "src", "workspace", "SeedsPage.tsx"),
  path.join(projectRoot, "src", "workspace", "SourcesPage.tsx"),
  path.join(projectRoot, "src", "workspace", "TermsPage.tsx"),
  path.join(projectRoot, "src", "workspace", "FactsPage.tsx"),
  path.join(projectRoot, "src", "workspace", "PersonPage.tsx"),
  path.join(projectRoot, "src", "workspace", "RelationsPage.tsx"),
  path.join(projectRoot, "src", "workspace", "TimelineResultsPage.tsx"),
  path.join(projectRoot, "src", "admin", "TasksPage.tsx"),
  path.join(projectRoot, "src", "admin", "ChangeSetsPage.tsx"),
  path.join(projectRoot, "src", "admin", "FactReviewPage.tsx"),
  path.join(projectRoot, "src", "admin", "TermReviewPage.tsx"),
  path.join(projectRoot, "src", "admin", "RelationReviewPage.tsx"),
  path.join(projectRoot, "src", "admin", "ReviewLogsPage.tsx"),
  path.join(projectRoot, "src", "lib", "api.ts"),
];

for (const filePath of requiredFiles) {
  assert.equal(fs.existsSync(filePath), true, `expected file to exist: ${filePath}`);
}

const routesSource = fs.readFileSync(
  path.join(projectRoot, "src", "app", "routes.tsx"),
  "utf8",
);

assert.equal(
  routesSource.includes('/workspace/manual'),
  true,
  "expected /workspace/manual route to be registered",
);
assert.equal(
  routesSource.includes('/workspace/terms'),
  true,
  "expected /workspace/terms route to be registered",
);
assert.equal(
  routesSource.includes('/workspace/facts'),
  true,
  "expected /workspace/facts route to be registered",
);
assert.equal(
  routesSource.includes('/workspace/persons/:seedId'),
  true,
  "expected /workspace/persons/:seedId route to be registered",
);
assert.equal(
  routesSource.includes('/workspace/relations'),
  true,
  "expected /workspace/relations route to be registered",
);
assert.equal(
  routesSource.includes('/workspace/timeline-results'),
  true,
  "expected /workspace/timeline-results route to be registered",
);
assert.equal(
  routesSource.includes('/admin/tasks'),
  true,
  "expected /admin/tasks route to be registered",
);
assert.equal(
  routesSource.includes('/admin/change-sets'),
  true,
  "expected /admin/change-sets route to be registered",
);
assert.equal(
  routesSource.includes('/admin/fact-reviews'),
  true,
  "expected /admin/fact-reviews route to be registered",
);
assert.equal(
  routesSource.includes('/admin/term-reviews'),
  true,
  "expected /admin/term-reviews route to be registered",
);
assert.equal(
  routesSource.includes('/admin/relation-reviews'),
  true,
  "expected /admin/relation-reviews route to be registered",
);
assert.equal(
  routesSource.includes('/admin/review-logs'),
  true,
  "expected /admin/review-logs route to be registered",
);

const seedsPageSource = fs.readFileSync(
  path.join(projectRoot, "src", "workspace", "SeedsPage.tsx"),
  "utf8",
);
const personPageSource = fs.readFileSync(
  path.join(projectRoot, "src", "workspace", "PersonPage.tsx"),
  "utf8",
);
const appShellSource = fs.readFileSync(
  path.join(projectRoot, "src", "app", "AppShell.tsx"),
  "utf8",
);
const tasksPageSource = fs.readFileSync(
  path.join(projectRoot, "src", "admin", "TasksPage.tsx"),
  "utf8",
);
const factReviewPageSource = fs.readFileSync(
  path.join(projectRoot, "src", "admin", "FactReviewPage.tsx"),
  "utf8",
);
const termReviewPageSource = fs.readFileSync(
  path.join(projectRoot, "src", "admin", "TermReviewPage.tsx"),
  "utf8",
);
const relationReviewPageSource = fs.readFileSync(
  path.join(projectRoot, "src", "admin", "RelationReviewPage.tsx"),
  "utf8",
);

assert.equal(
  seedsPageSource.includes("/workspace/persons/${record.id}"),
  true,
  "expected seeds page to link into the person page",
);
assert.equal(
  personPageSource.includes("基础时间线"),
  true,
  "expected person page to render a basic timeline section",
);
assert.equal(
  personPageSource.includes("关系结果"),
  true,
  "expected person page to render a relation section",
);
assert.equal(
  personPageSource.includes("时间线结果"),
  true,
  "expected person page to render a timeline result section",
);
assert.equal(
  personPageSource.includes("证据来源"),
  true,
  "expected person page to render evidence source columns",
);
assert.equal(
  appShellSource.includes("/workspace/manual"),
  true,
  "expected app shell to link to the manual page",
);
assert.equal(
  appShellSource.includes("/admin/change-sets"),
  true,
  "expected app shell to link to admin change sets",
);
assert.equal(
  appShellSource.includes("/admin/fact-reviews"),
  true,
  "expected app shell to link to admin fact reviews",
);
assert.equal(
  appShellSource.includes("/admin/term-reviews"),
  true,
  "expected app shell to link to admin term reviews",
);
assert.equal(
  appShellSource.includes("/admin/relation-reviews"),
  true,
  "expected app shell to link to admin relation reviews",
);
assert.equal(
  appShellSource.includes("/admin/review-logs"),
  true,
  "expected app shell to link to admin review logs",
);
assert.equal(
  tasksPageSource.includes("执行待处理任务"),
  true,
  "expected tasks page to render a run pending tasks action",
);
assert.equal(
  seedsPageSource.includes("查看人物"),
  true,
  "expected seeds page to link into person pages",
);
const sourcesPageSource = fs.readFileSync(
  path.join(projectRoot, "src", "workspace", "SourcesPage.tsx"),
  "utf8",
);
assert.equal(
  sourcesPageSource.includes("加入抓取队列"),
  true,
  "expected sources page to render an enqueue capture action",
);
assert.equal(
  sourcesPageSource.includes("加入标准项抽取队列"),
  true,
  "expected sources page to render an enqueue extract terms action",
);
assert.equal(
  sourcesPageSource.includes("加入事实抽取队列"),
  true,
  "expected sources page to render an enqueue extract facts action",
);
assert.equal(
  sourcesPageSource.includes("加入任免列表解析队列"),
  true,
  "expected sources page to render an enqueue announcement list action",
);
assert.equal(
  factReviewPageSource.includes("批量标记事实状态"),
  true,
  "expected fact review page to render a batch status action",
);
assert.equal(
  termReviewPageSource.includes("批量标记标准项状态"),
  true,
  "expected term review page to render a batch status action",
);
assert.equal(
  relationReviewPageSource.includes("批量标记状态"),
  true,
  "expected relation review page to render a batch status action",
);

console.log("workspace pages smoke test passed");
