/**
 * React Router Configuration
 * 
 * Defines all application routes for the movie recommendation journey:
 * 1. / - Welcome/home page
 * 2. /onboarding - User preferences (OTT services, genres, languages, content types)
 * 3. /psychometric - Mood and personality assessment
 * 4. /refine - Refine recommendations by liking/disliking titles
 * 5. /review - Review selections before generating final recommendations
 * 6. /recommendations - Display personalized recommendation results
 * 
 * Each route component has access to the global recommendation store via Zustand
 */

import { createBrowserRouter, Navigate } from 'react-router-dom';
import App from './App';

// Page components
import OnboardingScreen1 from './pages/OnboardingScreen1';
import OnboardingScreen2 from './pages/OnboardingScreen2';
import PreferencesPage from './pages/PreferencesPage';
import ReviewPage from './pages/ReviewPage';
import ResultsPage from './pages/ResultsPage';
import LoginPage from './pages/LoginPage';
import HomePage from '@/pages/HomePage';
import ProfilePage from './pages/ProfilePage';

/**
 * Route structure:
 * - Parent Layout: App (handles top-level layout, navigation)
 * - Index: Redirects to /onboarding (or /welcome for first-time users)
 * - All child routes are nested under the App layout
 */
export const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      {
        index: true,
        element: <Navigate to="/login" replace />,
      },
      {
        path: 'login',
        element: <LoginPage />,
      },
      {
        path: 'home',
        element: <HomePage />,
      },
      {
        path: 'profile',
        element: <ProfilePage />,
      },
      {
        path: 'onboarding',
        element: <OnboardingScreen1 />,
      },
      {
        path: 'psychometric',
        element: <OnboardingScreen2 />,
      },
      {
        path: 'refine',
        element: <PreferencesPage />,
      },
      {
        path: 'review',
        element: <ReviewPage />,
      },
      {
        path: 'recommendations',
        element: <ResultsPage />,
      },
      {
        path: '*',
        element: <Navigate to="/login" replace />,
      },
    ],
  },
]);
