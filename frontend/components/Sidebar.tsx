import Link from "next/link";

const secondaryItems = [
  "Opportunities",
  "Proposals",
  "Reviewer",
  "Budget",
  "Evaluation",
  "Submission Tracker",
  "Forecast",
  "Grant Coach",
];

export default function Sidebar() {
  return (
    <aside className="hidden md:flex w-64 shrink-0 min-h-screen flex-col border-r bg-white px-5 py-6">
      <div className="mb-8">
        <div className="text-xl font-bold text-indigo-600">GrantOS AI</div>
        <div className="mt-1 text-xs text-slate-500">
          AI Operating System for Grants
        </div>
      </div>

      <nav className="flex flex-col gap-1 text-sm">
        <Link
          href="/dashboard"
          className="rounded-lg px-3 py-2 font-medium hover:bg-indigo-50 hover:text-indigo-700"
        >
          Dashboard
        </Link>

        <Link
          href="/documents"
          className="rounded-lg px-3 py-2 font-medium hover:bg-indigo-50 hover:text-indigo-700"
        >
          Documents
        </Link>

        <Link
          href="/knowledge"
          className="rounded-lg px-3 py-2 font-medium hover:bg-indigo-50 hover:text-indigo-700"
        >
          Knowledge Base
        </Link>

        <div className="my-3 border-t" />

        {secondaryItems.map((item) => (
          <Link
            key={item}
            href="/dashboard"
            className="rounded-lg px-3 py-2 text-slate-600 hover:bg-slate-100"
          >
            {item}
          </Link>
        ))}
      </nav>

      <div className="mt-auto rounded-xl bg-slate-50 p-3">
        <div className="text-xs text-slate-500">Organization</div>
        <div className="mt-1 text-sm font-semibold">Your Organization</div>
      </div>
    </aside>
  );
}