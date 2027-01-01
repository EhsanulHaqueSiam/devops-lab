import { queryOptions } from "@tanstack/react-query"
import { Schema } from "effect"

export const LabId = Schema.String.check(Schema.isPattern(/^[a-z0-9][a-z0-9_-]*$/)).pipe(
  Schema.brand("LabId"),
)
type LabId = typeof LabId.Type

const lab = Schema.Struct({
  id: LabId,
  title: Schema.String,
  stage: Schema.Int,
  summary: Schema.String,
  difficulty: Schema.String,
  estimated_minutes: Schema.Int,
  tier: Schema.String,
  tags: Schema.Array(Schema.String),
  resources: Schema.Struct({
    memory_mb: Schema.optional(Schema.Int),
    cpus: Schema.optional(Schema.Int),
    disk_gb: Schema.optional(Schema.Int),
  }),
  progress: Schema.Literals(["not_started", "in_progress", "completed"]),
})

const topic = Schema.Struct({
  id: Schema.String,
  title: Schema.String,
  summary: Schema.String,
  skills: Schema.Array(Schema.String),
  core: Schema.Boolean,
  status: Schema.Literals(["todo", "learning", "done", "skip"]),
})

const roadmap = Schema.Struct({
  next_lab_id: Schema.NullOr(LabId),
  labs_completed: Schema.Int,
  labs_total: Schema.Int,
  topics_done: Schema.Int,
  topics_total: Schema.Int,
  stages: Schema.Array(Schema.Struct({
    stage: Schema.Int,
    title: Schema.String,
    subtitle: Schema.String,
    topics: Schema.Array(topic),
    labs: Schema.Array(lab),
  })),
})

const labDetail = Schema.Struct({
  ...lab.fields,
  guide: Schema.String,
  hints: Schema.Array(Schema.String),
  forwarded_ports: Schema.Array(Schema.Struct({ guest: Schema.Int, host: Schema.Int })),
  attempts: Schema.Int,
  last_result: Schema.NullOr(Schema.Struct({
    passed: Schema.Boolean,
    error: Schema.String,
    checks: Schema.Array(Schema.Struct({
      name: Schema.String,
      passed: Schema.Boolean,
      message: Schema.String,
      hint: Schema.String,
    })),
  })),
})

function localQuery<T>(path: string, schema: Schema.Decoder<T>) {
  const decode = Schema.decodeUnknownSync(schema)
  return queryOptions({
    queryKey: ["learner", path],
    networkMode: "always",
    retry: false,
    queryFn: async ({ signal }) => {
      const response = await fetch(path, { signal, cache: "no-store" })
      if (!response.ok) {
        throw new Error(`Request to ${path} failed (HTTP ${response.status})`)
      }
      const data: unknown = await response.json()
      return decode(data)
    },
  })
}

export const roadmapQuery = () => localQuery("/api/roadmap", roadmap)
export const labQuery = (id: LabId) => localQuery(`/api/labs/${id}`, labDetail)

export type LabSummary = typeof lab.Type
