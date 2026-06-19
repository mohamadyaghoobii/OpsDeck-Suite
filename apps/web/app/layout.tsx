import type { Metadata } from "next"
import "./styles.css"

export const metadata: Metadata = {
  title: "OpsDeck Suite",
  description: "Unified DevOps and DevSecOps review platform"
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
