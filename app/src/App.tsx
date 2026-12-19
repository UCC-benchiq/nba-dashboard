import { useEffect, useState } from 'react'

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from './components/Select'
import { fetchGame, fetchGames, type GameEntry, type GameFile } from './data'
import { gameLabel, momentLabel } from './format'
import { Scoreboard } from './Scoreboard'

export default function App() {
  const [games, setGames] = useState<GameEntry[]>([])
  const [gameId, setGameId] = useState<string | null>(null)
  const [gameFile, setGameFile] = useState<GameFile | null>(null)
  const [momentIndex, setMomentIndex] = useState(0)
  const [loadFailed, setLoadFailed] = useState(false)

  useEffect(() => {
    fetchGames()
      .then((index) => {
        setGames(index.games)
        setGameId(index.games[0]?.game_id ?? null)
      })
      .catch(() => setLoadFailed(true))
  }, [])

  useEffect(() => {
    if (gameId === null) return
    // Ignore the response if another game is selected before it arrives.
    let active = true
    fetchGame(gameId)
      .then((file) => {
        if (!active) return
        setGameFile(file)
        setMomentIndex(0)
      })
      .catch(() => {
        if (active) setLoadFailed(true)
      })
    return () => {
      active = false
    }
  }, [gameId])

  function selectGame(nextGameId: string) {
    // Drop the previous game's moments so its score is never shown with the new teams.
    setGameId(nextGameId)
    setGameFile(null)
    setMomentIndex(0)
  }

  if (loadFailed) {
    return (
      <main className="mx-auto max-w-5xl px-6 py-16">
        <p role="alert" className="text-lg text-danger">
          Couldn't load the game data. Check your connection and reload the page.
        </p>
      </main>
    )
  }

  const selectedGame = games.find((game) => game.game_id === gameId)
  const snapshots = gameFile?.game_id === gameId ? gameFile.snapshots : []
  const snapshot = snapshots[momentIndex] ?? null

  return (
    <main className="mx-auto max-w-5xl px-6 py-10 sm:py-16">
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="flex flex-col gap-2">
          <label htmlFor="game-select" className="text-sm text-muted">
            Game
          </label>
          <Select
            value={gameId ?? undefined}
            onValueChange={selectGame}
            disabled={games.length === 0}
          >
            <SelectTrigger id="game-select">
              <SelectValue placeholder="Loading games" />
            </SelectTrigger>
            <SelectContent>
              {games.map((game) => (
                <SelectItem key={game.game_id} value={game.game_id}>
                  {gameLabel(game)}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="flex flex-col gap-2">
          <label htmlFor="moment-select" className="text-sm text-muted">
            Moment
          </label>
          <Select
            value={snapshots.length > 0 ? String(momentIndex) : undefined}
            onValueChange={(value) => setMomentIndex(Number(value))}
            disabled={snapshots.length === 0}
          >
            <SelectTrigger id="moment-select">
              <SelectValue placeholder="Loading moments" />
            </SelectTrigger>
            <SelectContent>
              {snapshots.map((item, index) => (
                <SelectItem key={index} value={String(index)}>
                  {momentLabel(item)}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      </div>

      {selectedGame && (
        <div className="mt-8">
          <Scoreboard away={selectedGame.away} home={selectedGame.home} snapshot={snapshot} />
        </div>
      )}
    </main>
  )
}
