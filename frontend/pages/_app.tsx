import "../styles/globals.css";
import type { AppProps } from "next/app";
import Layout from "../components/Layout";
import Sidebar from "../components/Sidebar";
import { useRouter } from "next/router";

export default function App({ Component, pageProps }: AppProps) {
  const router = useRouter();

  const appRoutes = ["/dashboard", "/documents", "/knowledge"];
  const isApp = appRoutes.some((path) => router.pathname.startsWith(path));

  if (isApp) {
    return (
      <div className="min-h-screen bg-slate-50">
        <div className="flex min-h-screen">
          <Sidebar />
          <main className="flex-1 overflow-x-hidden">
            <Component {...pageProps} />
          </main>
        </div>
      </div>
    );
  }

  return (
    <Layout>
      <Component {...pageProps} />
    </Layout>
  );
}