// Display labels, per the "Frontend display rules" in docs/data-contract.md.
// Formatting only: no statistics are derived here (Principle I).

import type { GameEntry, Snapshot } from './data'

const REGULATION_PERIODS = 4

export function gameLabel(game: GameEntry): string {
  return `${game.away.abbreviation} @ ${game.home.abbreviation}, ${game.date}`
}

export function periodLabel(period: number): string {
  return period <= REGULATION_PERIODS ? `Q${period}` : `OT${period - REGULATION_PERIODS}`
}

export function momentLabel(snapshot: Snapshot): string {
  return `${periodLabel(snapshot.period)} ${snapshot.clock}`
}
