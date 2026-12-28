import FeaturesSection from '../components/FeaturesSection.jsx'
import HeroSection from '../components/HeroSection.jsx'
import SafetySection from '../components/SafetySection.jsx'
import WorkflowSteps from '../components/WorkflowSteps.jsx'

export default function LandingPage({ onNavigate, lenisRef, language = 'en' }) {
  const handleScrollToWorkflow = () => {
    if (lenisRef?.current) {
      lenisRef.current.scrollTo('#how-it-works')
      return
    }
    const el = document.getElementById('how-it-works')
    if (el) {
      el.scrollIntoView({ behavior: 'smooth' })
    }
  }

  return (
    <div>
      <HeroSection
        onNavigate={onNavigate}
        onScrollToWorkflow={handleScrollToWorkflow}
        language={language}
      />
      <WorkflowSteps language={language} />
      <FeaturesSection onNavigate={onNavigate} language={language} />
      <SafetySection language={language} />
    </div>
  )
}
