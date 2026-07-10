import Link from 'next/link'

export default function Home(){
  return (
    <div className="bg-white">
      <section className="max-w-7xl mx-auto px-6 py-20 text-center">
        <h1 className="text-4xl font-extrabold text-gray-900">GrantOS AI</h1>
        <p className="mt-4 text-xl text-gray-600">The AI Operating System for Winning More Grants</p>

        <p className="mt-6 max-w-2xl mx-auto text-gray-700">Transform organizational knowledge into winning grant proposals. Upload institutional documents, build an AI knowledge base, analyze opportunities, draft proposals, simulate reviewer feedback, and manage funding workflows.</p>

        <div className="mt-8 flex justify-center gap-4">
          <Link href="/onboarding" className="px-6 py-3 bg-indigo-600 text-white rounded-md shadow">Get Started</Link>
          <Link href="/login" className="px-6 py-3 border rounded-md text-indigo-600">Sign In</Link>
        </div>
      </section>

      <section className="bg-gray-50 py-16">
        <div className="max-w-7xl mx-auto px-6">
          <h2 className="text-2xl font-semibold">Features</h2>
          <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
            {[
              'Organizational Knowledge Base','Opportunity Matching','Proposal Generation','Reviewer Simulation',
              'Budget Builder','Evaluation Planning','Submission Tracking','Funding Forecast'
            ].map((f)=> (
              <div key={f} className="p-4 bg-white rounded-lg shadow-sm">
                <div className="font-medium text-gray-800">{f}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-6 py-16">
        <h2 className="text-2xl font-semibold">How it works</h2>
        <ol className="mt-6 grid grid-cols-1 md:grid-cols-6 gap-4 text-center">
          {['Upload Documents','Build Organizational Memory','Analyze Grants','Generate Proposals','Review & Improve','Track Funding'].map((s)=> (
            <li key={s} className="md:col-span-1 p-4 bg-white rounded-lg shadow-sm">{s}</li>
          ))}
        </ol>
      </section>

      <section className="bg-gray-50 py-12">
        <div className="max-w-4xl mx-auto px-6 text-center">
          <h3 className="text-xl font-semibold">Pricing</h3>
          <div className="mt-6 grid grid-cols-1 md:grid-cols-4 gap-4">
            {['Free','Professional','Consultant','Enterprise'].map((p)=> (
              <div key={p} className="p-6 bg-white rounded-lg shadow-sm">
                <div className="text-lg font-bold">{p}</div>
                <div className="mt-2 text-sm text-gray-600">Starting at {p === 'Free' ? 'Free' : '$99+'}/mo</div>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  )
}