import { useState } from 'react'
import { useRouter } from 'next/router'

export default function Onboarding(){
  const [name, setName] = useState('')
  const [type, setType] = useState('Non-profit')
  const [mission, setMission] = useState('')
  const [goals, setGoals] = useState('')
  const router = useRouter()

  function next(){
    // proceed to documents
    router.push('/documents')
  }

  return (
    <div className="max-w-3xl">
      <h1 className="text-2xl font-bold">Get started with your organization</h1>

      <div className="mt-6 grid grid-cols-1 gap-4">
        <div>
          <label className="block text-sm text-gray-600">Organization name</label>
          <input value={name} onChange={(e)=>setName(e.target.value)} className="mt-1 w-full rounded-md border p-2" placeholder="Your organization" />
        </div>

        <div>
          <label className="block text-sm text-gray-600">Organization type</label>
          <select value={type} onChange={(e)=>setType(e.target.value)} className="mt-1 w-full rounded-md border p-2">
            <option>Non-profit</option>
            <option>University</option>
            <option>Government</option>
            <option>Consultancy</option>
          </select>
        </div>

        <div>
          <label className="block text-sm text-gray-600">Mission</label>
          <textarea value={mission} onChange={(e)=>setMission(e.target.value)} className="mt-1 w-full rounded-md border p-2" />
        </div>

        <div>
          <label className="block text-sm text-gray-600">Primary funding goals</label>
          <input value={goals} onChange={(e)=>setGoals(e.target.value)} className="mt-1 w-full rounded-md border p-2" placeholder="e.g., Research grants, Capacity building" />
        </div>

        <div className="mt-4">
          <button onClick={next} className="px-4 py-2 bg-indigo-600 text-white rounded-md">Continue to Documents</button>
        </div>
      </div>
    </div>
  )
}
