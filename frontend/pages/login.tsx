export default function Login(){
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="w-full max-w-md rounded-2xl bg-white p-8 shadow-lg">
        <h1 className="text-2xl font-bold text-center text-gray-900">Sign in to GrantOS AI</h1>
        <p className="mt-2 text-center text-gray-600">Access your organization's AI-powered grant workspace</p>

        <form className="mt-8 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Email</label>
            <input type="email" className="mt-1 w-full rounded-lg border p-3" placeholder="you@organization.org" />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Password</label>
            <input type="password" className="mt-1 w-full rounded-lg border p-3" placeholder="Your password" />
          </div>

          <button className="w-full rounded-lg bg-indigo-600 py-3 text-white font-medium hover:bg-indigo-700">Sign In</button>
        </form>

        <div className="mt-6 text-center text-sm text-gray-600">
          <a href="/onboarding" className="text-indigo-600">Create an account</a>
        </div>
      </div>
    </div>
  )
}