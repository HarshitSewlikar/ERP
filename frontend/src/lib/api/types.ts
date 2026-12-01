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

export type Envelope<T> = { ok: true; data: T; meta: Record<string, unknown> }
