"use client"

import { StoreProvider } from "../lib/store"
import { Sidebar } from "./Sidebar"
import { Topbar } from "./Topbar"

export function Shell({ children }: { children: React.ReactNode }) {
  return (
    <StoreProvider>
      <div className="app-shell">
        <Sidebar />
        <div className="app-main">
          <Topbar />
          <div className="app-content">{children}</div>
        </div>
      </div>
    </StoreProvider>
  )
}
