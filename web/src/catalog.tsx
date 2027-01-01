import { createRoot } from "react-dom/client"
import { QueryClient, QueryClientProvider, useQuery } from "@tanstack/react-query"
import { createRootRoute, createRoute, createRouter, RouterProvider } from "@tanstack/react-router"
import { labQuery, roadmapQuery } from "./learning.ts"
import type { LabSummary } from "./learning.ts"

const root = createRootRoute()
const library = createRoute({
  getParentRoute: () => root,
  path: "/labs",
  validateSearch: (params: { q?: unknown; stage?: unknown; status?: unknown; preview?: unknown }) => ({
    q: typeof params.q === "string" ? params.q : undefined,
    stage: typeof params.stage === "number" ? params.stage : undefined,
    status: params.status === "completed" || params.status === "in_progress" ||
      params.status === "not_started" ? params.status : undefined,
    preview: typeof params.preview === "string" ? params.preview : undefined,
  }),
  component: Catalog,
})
const router = createRouter({ routeTree: root.addChildren([library]) })
declare module "@tanstack/react-router" {
  interface Register { router: typeof router }
}

const capitalize = (value: string) => value.charAt(0).toUpperCase() + value.slice(1)
const labels = {
  completed: "Passed",
  in_progress: "In progress",
  not_started: "Not started",
} satisfies Record<LabSummary["progress"], string>

function Preview({ lab }: { lab: LabSummary }) {
  const details = useQuery(labQuery(lab.id))
  const checks = details.data?.last_result?.checks
  return (
    <div className="lab-preview" id={lab.id}>
      <p>{lab.summary}</p>
      <p className="muted small">{lab.tags.join(" · ")}</p>
      {details.isPending && <p role="status">Loading lab details…</p>}
      {details.isError && <p role="alert">Could not load lab details. Open the guide to try again.</p>}
      {details.data && <>
        <p>{lab.resources.cpus ?? 1} vCPU · {lab.resources.disk_gb ?? 10} GB disk · {details.data.hints.length} hints</p>
        {checks && <p>Last check · {checks.filter(check => check.passed).length} of {checks.length} passed</p>}
      </>}
      <a className="btn primary" href={`/labs/${lab.id}`}>Open lab</a>
      <a className="ghost" href={`/labs/${lab.id}/preview`}>Full preview</a>
    </div>
  )
}

function Catalog() {
  const { data, isPending, isError, refetch } = useQuery(roadmapQuery())
  const search = library.useSearch()
  const navigate = library.useNavigate()
  function update(patch: Partial<typeof search>) {
    void navigate({ search: { ...search, preview: undefined, ...patch }, replace: true, resetScroll: false })
  }
  if (isPending) {
    return <p role="status">Loading labs…</p>
  }
  if (isError) {
    return (
      <p role="alert">
        Could not load the lab library.{" "}
        <button type="button" className="btn" onClick={() => { void refetch() }}>Retry</button>
      </p>
    )
  }
  const query = search.q?.trim().toLowerCase() ?? ""
  const matches = data.stages.flatMap(stage => stage.labs).filter(lab =>
    (search.stage === undefined || search.stage === lab.stage) &&
    (!search.status || lab.progress === search.status) &&
    [lab.title, lab.id, lab.summary, ...lab.tags].join(" ").toLowerCase().includes(query)
  )
  return <>
    <div className="library-fields" role="search">
      <input type="search" name="q" placeholder="Search labs, tools or skills…" aria-label="Search labs"
        autoComplete="off" autoFocus={location.hash === "#search"} value={search.q ?? ""} onChange={e => update({ q: e.target.value || undefined })} />
      <select aria-label="Stage" name="stage" value={search.stage ?? ""}
        onChange={e => update({ stage: e.target.value ? Number(e.target.value) : undefined })}>
        <option value="">All stages</option>
        {data.stages.map(stage => <option key={stage.stage} value={stage.stage}>{stage.stage}. {stage.title}</option>)}
      </select>
      <select aria-label="Progress" name="status" value={search.status ?? ""}
        onChange={e => update({ status: e.target.value || undefined })}>
        <option value="">All progress</option>
        {Object.entries(labels).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select>
    </div>
    <div className="library-count">
      <span role="status">{matches.length} of {data.labs_total} labs</span>
      {(search.status || search.stage !== undefined || search.q) &&
        <button type="button" onClick={() => update({ q: undefined, stage: undefined, status: undefined })}>Clear filters</button>}
    </div>
    <div className="catalog-list">
      {matches.length === 0 && <p>No labs match. Try another tool or stage.</p>}
      {matches.map(lab => {
        const expanded = search.preview === lab.id
        return <article key={lab.id}>
          <div className="library-row">
            <span className="library-number" data-stage={lab.stage} aria-label={`Stage ${lab.stage}`}>{String(lab.stage).padStart(2, "0")}</span>
            <a href={`/labs/${lab.id}`}>{lab.title}
              <small>{lab.estimated_minutes} min · {(lab.resources.memory_mb ?? 1024) / 1024} GB RAM · {capitalize(lab.difficulty)} · {capitalize(lab.tier)}</small>
            </a>
            <span className={lab.progress}>{labels[lab.progress]}</span>
            <button type="button" className="ghost" aria-expanded={expanded} aria-label={`Details for ${lab.title}`}
              onClick={() => update({ preview: expanded ? undefined : lab.id })}>{expanded ? "Close" : "Details"}</button>
          </div>
          {expanded && <Preview lab={lab} />}
        </article>
      })}
    </div>
  </>
}

const target = document.getElementById("catalog")
if (target) {
  const client = new QueryClient()
  createRoot(target).render(
    <QueryClientProvider client={client}><RouterProvider router={router} /></QueryClientProvider>,
  )
}
