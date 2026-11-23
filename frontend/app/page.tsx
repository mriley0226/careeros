import Link from "next/link";

type Posting = {
  provider: string;
  board: string;
  native_id: string;
  employer: string;
  title: string;
  location: string | null;
  canonical_url: string;
  source_published_at: string | null;
  source_updated_at: string | null;
  first_seen_at: string;
  last_seen_at: string;
};

type PostingPage = { jobs: Posting[]; next_offset: number | null };

const dateFormat = new Intl.DateTimeFormat("en-US", { dateStyle: "medium", timeZone: "UTC" });

function DateValue({ value }: { value: string }) {
  return <time dateTime={value}>{dateFormat.format(new Date(value))} UTC</time>;
}

async function getJobs(query: string, offset: number): Promise<PostingPage | null> {
  const params = new URLSearchParams({ q: query, offset: String(offset) });
  try {
    const api = process.env.CAREEROS_API_URL ?? "http://127.0.0.1:8000";
    const response = await fetch(api + "/jobs?" + params, {
      cache: "no-store", signal: AbortSignal.timeout(5000),
    });
    return response.ok ? await response.json() : null;
  } catch {
    return null;
  }
}

export default async function Discover({
  searchParams,
}: {
  searchParams: Promise<{ q?: string | string[]; offset?: string | string[] }>;
}) {
  const params = await searchParams;
  const query = typeof params.q === "string" ? params.q.trim().slice(0, 120) : "";
  const requested = typeof params.offset === "string" ? Number(params.offset) : 0;
  const offset = Number.isSafeInteger(requested) && requested >= 0 && requested <= 100000 ? requested : 0;
  const page = await getJobs(query, offset);

  return (
    <main>
      <header>
        <p className="brand">CareerOS</p>
        <h1>Discover</h1>
        <p className="muted">Public job postings from the employer boards you sync.</p>
      </header>
      <form action="/" method="get" role="search">
        <label htmlFor="q">Search job titles, companies, or locations</label>
        <div className="search">
          <input id="q" name="q" type="search" defaultValue={query} maxLength={120} />
          <button type="submit">Search</button>
        </div>
      </form>
      {!page ? <p className="notice" role="alert">Job data is temporarily unavailable. Try reloading in a moment.</p>
        : page.jobs.length === 0 && <p className="notice">
          {query ? "No postings match your search." : offset ? "No postings on this page." : "No postings yet. Sync a public employer board to get started."}
        </p>}
      {page && page.jobs.length > 0 && (
        <ul className="postings" aria-label="Job postings">
          {page.jobs.map((job) => (
            <li key={JSON.stringify([job.provider, job.board, job.native_id])}>
              <p className="employer">{job.employer}</p>
              <h2><a href={job.canonical_url} rel="noreferrer">{job.title}</a></h2>
              <p className="muted">{job.location ?? "Location unavailable"}</p>
              <dl>
                {job.source_published_at && <div><dt>Source publication</dt><dd><DateValue value={job.source_published_at} /></dd></div>}
                {job.source_updated_at && <div><dt>Source update</dt><dd><DateValue value={job.source_updated_at} /></dd></div>}
                <div><dt>First seen</dt><dd><DateValue value={job.first_seen_at} /></dd></div>
                <div><dt>Last seen</dt><dd><DateValue value={job.last_seen_at} /></dd></div>
              </dl>
            </li>
          ))}
        </ul>
      )}
      {(offset > 0 || page?.next_offset != null) && (
        <nav aria-label="Posting pages">
          {offset > 0 && <Link href={{ pathname: "/", query: { q: query, offset: Math.max(0, offset - 25) } }}>Previous page</Link>}
          {page?.next_offset != null && <Link href={{ pathname: "/", query: { q: query, offset: page.next_offset } }}>Next page</Link>}
        </nav>
      )}
    </main>
  );
}
