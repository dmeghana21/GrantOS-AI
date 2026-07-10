import Link from 'next/link'

function StatCard({title, value}:{title:string, value:string}){
  return (
    <div className="p-4 bg-white rounded-lg shadow-sm">
      <div className="text-sm text-gray-500">{title}</div>
      <div className="mt-2 text-2xl font-semibold text-gray-900">{value}</div>
    </div>
  )
}

export default function Dashboard(){
  return (
    <div>
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <div className="flex gap-2">
          <Link href="/documents" className="px-3 py-2 bg-indigo-600 text-white rounded">Upload Documents</Link>
          <Link href="/knowledge" className="px-3 py-2 border rounded">Ask Knowledge</Link>
        </div>
      </header>

      <section className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
        <StatCard title="Documents Uploaded" value="12" />
        <StatCard title="Knowledge Base Status" value="Healthy" />
        <StatCard title="Active Opportunities" value="3" />
      </section>

      <section className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
        <StatCard title="Draft Proposals" value="2" />
        <StatCard title="Submission Deadlines" value="4" />
        <StatCard title="Estimated Funding Pipeline" value="$1.2M" />
      </section>

      <section className="mt-8">
        <div className="flex justify-between items-center">
          <h2 className="text-lg font-semibold">Recent Activity</h2>
          <Link href="/documents" className="text-sm text-indigo-600">View all</Link>
        </div>
        <div className="mt-4 space-y-2">
          <div className="p-3 bg-white rounded shadow-sm">Uploaded: Institutional Policies.pdf</div>
          <div className="p-3 bg-white rounded shadow-sm">Processed: 2026-07-09</div>
        </div>
      </section>

      <section className="mt-8">
        <h2 className="text-lg font-semibold">AI Recommendations</h2>
        <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="p-4 bg-white rounded shadow-sm">Opportunity match: Federal Research Grant — 82% fit</div>
          <div className="p-4 bg-white rounded shadow-sm">Suggested budget adjustments for Proposal A</div>
        </div>
      </section>
    </div>
  )
}