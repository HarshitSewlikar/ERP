import type { components } from './types.gen'

type Schemas = components['schemas']

export type LoginInitRequest = Schemas['LoginInitRequestRequest']
export type LoginInitResponse = Schemas['LoginInitResponse']
export type LoginFinalizeRequest = Schemas['LoginFinalizeRequestRequest']
export type LoginFinalizeResponse = Schemas['LoginFinalizeResponse']
export type ProfitCentreChoice = Schemas['ProfitCentreChoice']
export type FinancialYearChoice = Schemas['FinancialYearChoice']
export type ErrorEnvelope = Schemas['ErrorEnvelope']
export type SwitchContextChoices = Schemas['SwitchContextChoices']
export type SwitchContextRequest = Schemas['SwitchContextRequestRequest']
export type Me = Schemas['Me']
export type MyRights = Schemas['MyRights']
export type RightsFlags = Schemas['RightsFlags']
export type ChangePasswordRequest = Schemas['ChangePasswordRequestRequest']
export type ModuleTile = Schemas['ModuleTile']
export type MenuTree = Schemas['MenuTree']
export type Epochs = Schemas['Epochs']
export type CompanyName = Schemas['CompanyName']

/** The menu tree repeats. The generated schema types `children` as open objects, so the recursion is named here. */
export type MenuNode = {
  menu_id: number
  menu_name: string
  route_path: string
  is_report: boolean
  form_name: string
  permissions: RightsFlags
  children: MenuNode[]
}

export type Envelope<T> = { ok: true; data: T; meta: Record<string, unknown> }
