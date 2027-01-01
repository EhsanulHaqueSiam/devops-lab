import { expect, test } from "@playwright/test"

test.beforeEach(async ({ page, baseURL }) => {
  await page.route("**/*", route => route.request().url().startsWith(baseURL + "/")
    ? route.continue() : route.abort())
})

test("illustrated previews, stage links and footer lead back to the course", async ({ page }) => {
  await page.goto("/")
  await expect(page.locator("header .brand-mark")).toHaveAttribute("src", /\/static\/logo\.svg/)
  await expect(page.locator(".preview-card")).toHaveCount(4)
  await page.getByRole("link", { name: "Preview", exact: true }).click()
  await expect(page).toHaveURL(/\/labs\/linux-service-rescue\/preview$/)
  await expect(page.locator(".preview-steps li")).toHaveCount(3)
  await page.getByRole("link", { name: "Back to top" }).click()
  await expect(page.locator("header")).toBeInViewport()
  await page.locator("footer").getByRole("link", { name: "Roadmap" }).click()
  await expect(page.locator("#stages")).toBeInViewport()
  await page.getByRole("link", { name: "Lab previews" }).click()
  await expect(page.locator("#stages")).toBeHidden()
  await page.getByRole("link", { name: /Preview Debug Docker Compose/ }).click()
  await expect(page.getByRole("link", { name: "Practice without a VM" })).toBeVisible()
  await page.goto("/#stage-2")
  await expect(page.locator("#stage-2 .lab-link")).toBeVisible()
})

test("the workstation and every stage illustration render offline", async ({ page }) => {
  await page.goto("/")
  const drawings = page.locator(".lab-art svg")
  const rendered = () => drawings.evaluateAll(nodes =>
    nodes.filter(svg => (svg.querySelector("use")?.getBBox().height ?? 0) > 0).length
  )
  await expect.poll(rendered).toBe(5)
  const labs = await page.locator("#stages .lab-link").evaluateAll(links =>
    links.map(link => link.getAttribute("href")).filter(path => path !== null)
  )
  expect(labs.length).toBeGreaterThan(0)
  for (const lab of labs) {
    await page.goto(`${lab}/preview`)
    await expect.poll(rendered, { message: lab }).toBe(1)
  }
})

test.describe("server-rendered catalog", () => {
  test.use({ javaScriptEnabled: false })

  test("search, details and previews work without the optional client", async ({ page }) => {
    await page.goto("/labs")
    await page.getByRole("searchbox").fill("docker compose")
    await page.getByLabel("Stage", { exact: true }).selectOption("2")
    await page.getByRole("button", { name: "Search" }).click()
    await expect(page.locator(".library-row")).toHaveCount(1)
    await page.getByRole("link", { name: /Details for Fix a broken Docker/ }).click()
    await page.getByRole("link", { name: "Full preview" }).click()
    await expect(page.locator("h1")).toHaveText("Fix a broken Docker Compose app")
    await expect(page.locator(".preview-steps")).toContainText("Redis")
  })
})

test("practice gives feedback without grading the VM", async ({ page }) => {
  await page.goto("/")
  await page.getByRole("link", { name: /Practice without a VM/ }).click()
  await expect(page.locator("#practice-pane")).toBeVisible()
  await page.getByRole("button", { name: "Python API", exact: false }).click()
  await expect(page.locator(".diagram figcaption")).toContainText("other containers")
  const check = page.getByRole("button", { name: "Check settings" })
  await check.click()
  await expect(page.locator("#practice-result")).toContainText("0 of 3")
  await page.getByLabel("web · ports").fill("8080:80")
  await page.getByLabel("api · BIND_ADDR").fill("0.0.0.0")
  await page.getByLabel("api · REDIS_HOST").fill("redis")
  await check.click()
  await expect(page.locator("#practice-result")).toContainText("All three settings are correct")
  await page.getByRole("button", { name: "Start over" }).click()
  await expect(page.getByLabel("web · ports")).toHaveValue("8080:8080")
  await expect(page.locator("#practice-result")).toBeEmpty()
  await expect(page.locator("#nav-xp")).toHaveText("0 XP")
  const state = await page.request.get("/api/labs/compose-broken-app")
  expect(await state.json()).toMatchObject({ attempts: 0, progress: "not_started" })
})

test("the roadmap and curriculum track study without a VM", async ({ page }) => {
  await page.goto("/")
  await page.getByRole("link", { name: "All 11 stages" }).click()
  await page.locator("#stage-2 summary").click()
  await page.getByRole("button", { name: /Docker Compose stacks/ }).click()
  await page.getByRole("button", { name: "Done", exact: true }).click()
  await expect(page.locator("#nav-xp")).toHaveText("15 XP")
  await page.keyboard.press("Escape")
  await expect(page.locator("#topic-docker-compose")).toBeFocused()
  await page.getByRole("link", { name: /Linux reference/ }).click()
  await expect(page.locator("#commands-pane")).toBeVisible()
  await page.locator("#cmd-search").fill("chmod")
  await expect(page.locator("#cmd-list details:visible").first()).toContainText("chmod")
  await page.locator("#tab-learn").click()
  await page.getByRole("button", { name: "Mark done" }).click()
  await expect(page.locator("#open-index")).toContainText("1/13")
  await page.locator("#open-index").click()
  await expect(page.getByRole("dialog")).toBeVisible()
  await page.keyboard.press("Escape")
  await page.goto("/certifications")
  await page.locator("#objective-0-0").check()
  await expect(page.locator("#track-rhcsa")).toContainText("1/")
  await expect(page.locator("#nav-xp")).toHaveText("50 XP")
})

test("lab search, start, grade and recheck with the test runtime", async ({ page }) => {
  await page.goto("/labs")
  await expect(page.getByRole("button", { name: /Details for Fix a broken Docker/ })).toBeVisible()
  await page.getByRole("searchbox").fill("docker compose")
  await page.getByLabel("Stage", { exact: true }).selectOption("2")
  await expect(page.locator(".library-row")).toHaveCount(1)
  await page.getByRole("button", { name: /Details for Fix a broken Docker/ }).click()
  await page.reload()
  await page.getByRole("link", { name: "Open lab", exact: true }).click()
  await page.getByRole("button", { name: "Start lab" }).click()
  const check = page.getByRole("button", { name: "Check my work" })
  await check.click()
  await expect(page.locator("#check-result")).toContainText("First-Try Ace")
  await check.click()
  await expect(page.locator("#check-result")).toContainText("All checks passed")
  await expect(page.locator("#check-result")).not.toContainText("XP earned")
  await page.goto("/")
  await page.getByRole("link", { name: "All 11 stages" }).click()
  await expect(page.locator("#stage-2 summary")).toContainText("Passed")
  await expect(page.locator(".lab-tally")).toContainText("1 of 17")
})

test("phone navigation and pages fit the viewport", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 })
  await page.goto("/")
  await page.getByRole("button", { name: "Navigation" }).click()
  await page.getByRole("link", { name: "Labs", exact: true }).click()
  await expect(page.locator(".library-count")).toBeVisible()
  for (const path of ["/", "/labs", "/labs/compose-broken-app/preview", "/labs/compose-broken-app", "/linux", "/roadmaps/linux",
    "/exams/cka", "/certifications", "/login", "/rewards", "/preflight", "/home"]) {
    const response = await page.goto(path)
    expect(response?.ok(), path).toBe(true)
    await expect(page.locator("h1")).toHaveCount(1)
    expect(await page.evaluate(() => document.documentElement.scrollWidth), path).toBeLessThanOrEqual(375)
  }
})

test("a local profile keeps its own progress and certificate name", async ({ page }) => {
  await page.goto("/signup")
  await page.getByLabel("Full name").fill("Test Learner")
  await page.getByLabel("Email").fill("learner@example.test")
  const password = crypto.randomUUID()
  await page.locator('input[name="password"]').fill(password)
  await page.getByLabel("Confirm password").fill(password)
  await page.getByRole("button", { name: "Sign up" }).click()
  await expect(page.locator("#nav-xp")).toHaveText("0 XP")
  await page.getByLabel("Certificate name").fill("Learner Example")
  await page.getByRole("button", { name: "Save", exact: true }).click()
  await expect(page).toHaveURL(/\/rewards$/)
  await expect(page.getByLabel("Certificate name")).toHaveValue("Learner Example")
  await page.getByRole("link", { name: "Profile for Test Learner" }).click()
  await page.getByLabel("Role", { exact: true }).fill("SRE")
  await page.getByRole("button", { name: "Save profile" }).click()
  await expect(page.getByText("SRE", { exact: true })).toBeVisible()
  await page.getByRole("button", { name: "Log out" }).click()
  await expect(page.getByRole("link", { name: "Log in" })).toBeVisible()
})

test("white theme survives navigation and shortcuts focus search", async ({ page }) => {
  await page.goto("/")
  await page.getByRole("button", { name: "Use white theme" }).click()
  await page.keyboard.press("/")
  await expect(page.getByRole("button", { name: /Details for Fix a broken Docker/ })).toBeVisible()
  await expect(page.getByRole("searchbox")).toBeFocused()
  await expect(page.getByRole("button", { name: "Use dark theme" })).toBeVisible()
  await page.goto("/labs/linux-service-rescue")
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light")
  await page.getByRole("button", { name: "Use dark theme" }).click()
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark")
})

test("theme and terminal controls work when the browser blocks storage", async ({ page }) => {
  const errors: Array<Error> = []
  page.on("pageerror", error => errors.push(error))
  await page.addInitScript(() => {
    for (const key of ["localStorage", "sessionStorage"]) {
      Object.defineProperty(window, key, {
        get() { throw new DOMException("Storage blocked", "SecurityError") },
      })
    }
  })
  await page.goto("/labs/linux-service-rescue")
  await page.getByRole("button", { name: "Use white theme" }).click()
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light")
  await page.evaluate(() => window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true })))
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light")
  await page.getByRole("button", { name: "Start lab" }).click()
  await expect(page.getByRole("button", { name: "Check my work" })).toBeVisible()
  await page.getByRole("tab", { name: "Terminal" }).click()
  await expect(page.locator("#terminal .xterm")).toBeVisible()
  await page.getByRole("button", { name: "Increase terminal font size" }).click()
  await page.getByRole("button", { name: "Decrease terminal font size" }).click()
  expect(errors).toEqual([])
})

test("the Compose diagram marks the last failed connection and clears it on success", async ({ page }) => {
  await page.request.post("/_test/compose-failure")
  await page.goto("/labs/compose-broken-app")
  const start = page.getByRole("button", { name: "Start lab" })
  await page.locator("#status .status-row").waitFor()
  if (await start.isVisible()) {
    await start.click()
  }
  const check = page.getByRole("button", { name: "Check my work" })
  await expect(page.locator(".diagram-link[data-failed]")).toHaveCount(1)
  await expect(page.locator(".fault-text")).toContainText("nginx → Python API failed")
  await check.click()
  await expect(page.locator(".diagram-link[data-failed]")).toHaveCount(0)
})

test("reduced motion keeps the whole lesson usable without moving panels", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" })
  await page.goto("/labs/compose-broken-app")
  await page.locator("#tab-hints").click()
  await expect(page.locator("#hints-pane")).toBeVisible()
  await page.locator("#theme-toggle").click()
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light")
  expect(await page.evaluate(() => document.getAnimations().length)).toBe(0)
})
