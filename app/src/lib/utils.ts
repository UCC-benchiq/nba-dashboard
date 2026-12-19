// Tremor Raw utilities. Colors reference the theme tokens in src/index.css.

import clsx, { type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cx(...args: ClassValue[]) {
  return twMerge(clsx(...args))
}

// Tremor Raw focusInput
export const focusInput = [
  // base
  'focus:ring-2',
  // ring color
  'focus:ring-accent/30',
  // border color
  'focus:border-accent',
]

// Tremor Raw focusRing
export const focusRing = [
  // base
  'outline outline-offset-2 outline-0 focus-visible:outline-2',
  // outline color
  'outline-accent',
]

// Tremor Raw hasErrorInput
export const hasErrorInput = [
  // base
  'ring-2',
  // border color
  'border-danger',
  // ring color
  'ring-danger/30',
]
