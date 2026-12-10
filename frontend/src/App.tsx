import { useActivities } from './hooks/useActivities'
import { useState } from 'react'
import { useHeatmap } from './hooks/useHeatmap'
import { getAvailableYears } from './lib/yearFilter'
import { useTrainingLoad } from './hooks/useTrainingLoad'
import Dashboard from './components/Dashboard'

function App() {
  const { activities, loading, error } = useActivities()
  const { dailyDistances } = useHeatmap()
  const { trainingLoad } = useTrainingLoad()
  const [year, setYear] = useState<number>(new Date().getFullYear())

  return (
    <Dashboard
      years={getAvailableYears(activities)}
      selectedYear={year}
      onYearChange={setYear}
      loading={loading}
      error={error}
      activities={activities}
      dailyDistances={dailyDistances}
      trainingLoad={trainingLoad}
    />
  )
}

export default App
