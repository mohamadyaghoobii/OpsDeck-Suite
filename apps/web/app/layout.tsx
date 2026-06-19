import type { Metadata } from "next"
import "./styles.css"
import { Shell } from "../components/Shell"

export const metadata: Metadata = {
  title: "OpsDeck Suite — Unified DevSecOps Review Platform",
  description: "Unified DevOps and DevSecOps review platform for Kubernetes, containers, CI/CD, IaC, secrets, and dependencies.",
  icons: { icon: "/favicon.svg" },
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  )
}
