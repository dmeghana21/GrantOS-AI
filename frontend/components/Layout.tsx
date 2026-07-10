import React from 'react'
import Header from './Header'

export default function Layout({ children }: { children: React.ReactNode }){
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <div className="max-w-7xl mx-auto px-6 py-10">{children}</div>
      <footer className="border-t mt-12 bg-white">
        <div className="max-w-7xl mx-auto px-6 py-8 flex flex-col md:flex-row justify-between text-sm text-gray-600">
          <div>
            <div className="font-semibold text-gray-800">GrantOS AI</div>
            <div>© {new Date().getFullYear()} GrantOS AI</div>
          </div>
          <div className="mt-4 md:mt-0">
            <div>Terms · Privacy · Contact</div>
          </div>
        </div>
      </footer>
    </div>
  )
}