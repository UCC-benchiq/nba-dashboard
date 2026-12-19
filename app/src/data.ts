// Types and loaders for the pipeline output described in docs/data-contract.md.
// The dashboard only reads these files; it computes nothing from them (Principle I).

export interface Team {
  team_id: number
  abbreviation: string
}

export interface GameEntry {
  game_id: string
  date: string // YYYY-MM-DD
  home: Team
  away: Team
}

export interface GamesIndex {
  schema_version: string
  games: GameEntry[]
}

export interface Snapshot {
  period: number
  clock: string // MM:SS remaining in the period
  seconds_elapsed: number
  home_score: number
  away_score: number
}

export interface GameFile {
  schema_version: string
  game_id: string
  snapshots: Snapshot[]
}

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${import.meta.env.BASE_URL}${path}`)
  if (!response.ok) {
    throw new Error(`Request for ${path} failed with status ${response.status}`)
  }
  return (await response.json()) as T
}

export function fetchGames(): Promise<GamesIndex> {
  return getJson<GamesIndex>('data/games.json')
}

export function fetchGame(gameId: string): Promise<GameFile> {
  return getJson<GameFile>(`data/games/${gameId}.json`)
}
