/** Every route carries this (section 4.8, plan E-04). menuCode is the open screen's form, when there is one. */
export type RouteHandle = {
  auth: boolean
  module?: string
  menuCode?: string
}
