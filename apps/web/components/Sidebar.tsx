"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { Icon } from "./Icon"

const nav = [
  { href: "/", label: "Overview", icon: "overview" },
  { href: "/projects", label: "Projects", icon: "projects" },
  { href: "/analyze", label: "Analyze", icon: "analyze" },
  { href: "/modules", label: "Modules", icon: "modules" },
  { href: "/findings", label: "Findings", icon: "findings" },
  { href: "/reports", label: "Reports", icon: "reports" },
  { href: "/integrations", label: "Integrations", icon: "integrations" },
  { href: "/settings", label: "Settings", icon: "settings" },
]

export function Sidebar() {
  const pathname = usePathname()

  function isActive(href: string) {
    if (href === "/") return pathname === "/"
    return pathname.startsWith(href)
  }

  return (
    <aside className="sidebar">
      <Link href="/" className="brand">
        <span className="brand-mark">
          <Icon name="shield" />
        </span>
        <span className="brand-text">
          <strong>OpsDeck</strong>
          <small>Suite</small>
        </span>
      </Link>
      <nav className="nav">
        {nav.map((item) => (
          <Link key={item.href} href={item.href} className={isActive(item.href) ? "nav-item active" : "nav-item"}>
            <Icon name={item.icon} className="nav-icon" />
            <span>{item.label}</span>
          </Link>
        ))}
      </nav>
      <div className="sidebar-foot">
        <span className="dot" />
        Local mode · embedded analyzers
      </div>
    </aside>
  )
}
