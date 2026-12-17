import { lazy, type ComponentType, type LazyExoticComponent } from 'react'

export type ToolPage = ComponentType | LazyExoticComponent<ComponentType>
export type ToolPages = Record<string, ToolPage>

/**
 * The page of each tool, by slug. Each page is loaded lazily, so a tool's code is only
 * downloaded when someone opens it. Add a line here when a tool gets a page.
 */
export const toolPages: ToolPages = {
  prazos: lazy(() => import('./prazos/PrazosPage')),
}
