import Link from 'next/link'

export default function Header(){
  return (
    <header className="w-full border-b bg-white">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="text-indigo-600 font-bold text-xl">GrantOS AI</div>
          <div className="text-sm text-gray-600">The AI Operating System for Winning More Grants</div>
        </div>
        <nav className="flex items-center gap-4">
          <Link href="/login" className="text-sm text-gray-700 hover:text-indigo-600">Sign In</Link>
          <Link href="/onboarding" className="px-3 py-2 bg-indigo-600 text-white rounded text-sm">Get Started</Link>
        </nav>
      </div>
    </header>
  )
}
