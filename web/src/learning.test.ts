import assert from "node:assert/strict"
import { execFileSync } from "node:child_process"
import { test } from "node:test"
import { fileURLToPath } from "node:url"
import { QueryClient, onlineManager } from "@tanstack/react-query"
import { Schema } from "effect"
import { LabId, labQuery, roadmapQuery } from "./learning.ts"

await test("the offline client reads every lab from the controller", async (t) => {
  const query = new QueryClient()
  onlineManager.setOnline(false)
  t.after(() => {
    onlineManager.setOnline(true)
    query.clear()
  })

  const payload = execFileSync("python", ["fixtures.py"], {
    cwd: fileURLToPath(new URL("..", import.meta.url)),
    encoding: "utf8",
    env: { ...process.env, PYTHONPATH: "../apps/controller" },
  })
  const responses = new Map(Schema.decodeUnknownSync(
    Schema.Array(Schema.Tuple([Schema.String, Schema.String])),
  )(JSON.parse(payload)))
  t.mock.method(globalThis, "fetch", async (path: string) => {
    const body = responses.get(path)
    return body ? new Response(body) : new Response(null, { status: 404 })
  })

  const course = await query.fetchQuery(roadmapQuery())
  const labs = course.stages.flatMap((stage) => stage.labs)
  assert.equal(labs.length, course.labs_total)
  assert.equal(course.next_lab_id, "linux-service-rescue")
  for (const lab of labs) {
    const detail = await query.fetchQuery(labQuery(lab.id))
    assert.equal(detail.title, lab.title)
    assert.ok(detail.guide.length > 0)
    assert.equal(detail.last_result, null)
  }
  await assert.rejects(query.fetchQuery(labQuery(Schema.decodeUnknownSync(LabId)("unknown"))), /404/)
  responses.set("/api/roadmap", '{"stages":[]}')
  await assert.rejects(query.fetchQuery(roadmapQuery()), /next_lab_id/)
})
