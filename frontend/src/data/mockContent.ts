/**
 * Mock Content Data for Preferences Refinement Screen
 *
 * Provides sample content across 5 categories:
 * - Popular Movies
 * - Popular Series
 * - Famous Directors
 * - Award-Winning Content
 * - Regional Favorites
 *
 * Used to gather feedback on titles, directors, and content preferences
 */

export interface ContentItem {
  id: string;
  title: string;
  type: 'movie' | 'series' | 'director';
  year?: number;
  posterUrl: string;
  language?: string;
  genres?: string[];
  director?: string;
  rating?: number;
  description?: string;
}

export interface ContentSection {
  id: string;
  title: string;
  description: string;
  items: ContentItem[];
}

// Sample poster URLs (using placeholder service)
const POSTER_BASE = 'https://via.placeholder.com/300x450/1a1a2e/e11d48';

// Popular Movies
export const POPULAR_MOVIES: ContentItem[] = [
  {
    id: 'popMovie-1',
    title: 'The Quantum Paradox',
    type: 'movie',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Quantum+Paradox`,
    language: 'English',
    genres: ['Science Fiction', 'Thriller'],
    director: 'Christopher Nolan',
    rating: 8.5,
    description: 'A mind-bending sci-fi thriller about parallel universes',
  },
  {
    id: 'popMovie-2',
    title: 'Dancing Through Heartbreak',
    type: 'movie',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Dancing+Heartbreak`,
    language: 'English',
    genres: ['Romance', 'Drama'],
    director: 'Greta Gerwig',
    rating: 7.8,
    description: 'A romantic drama set in the world of professional dance',
  },
  {
    id: 'popMovie-3',
    title: 'Midnight in Mumbai',
    type: 'movie',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Midnight+Mumbai`,
    language: 'Hindi',
    genres: ['Crime', 'Drama'],
    director: 'Navdeep Singh',
    rating: 8.2,
    description: 'A gritty crime tale set in the streets of Mumbai',
  },
  {
    id: 'popMovie-4',
    title: 'The Last Guardian',
    type: 'movie',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Last+Guardian`,
    language: 'English',
    genres: ['Action', 'Fantasy'],
    director: 'Denis Villeneuve',
    rating: 8.7,
    description: 'Epic fantasy action about a warrior protecting the realm',
  },
  {
    id: 'popMovie-5',
    title: 'Winter in Seoul',
    type: 'movie',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Winter+Seoul`,
    language: 'Korean',
    genres: ['Drama', 'Romance'],
    director: 'Bong Joon-ho',
    rating: 7.9,
    description: 'A poignant story of love and loss in snowy Seoul',
  },
  {
    id: 'popMovie-6',
    title: 'Code Red',
    type: 'movie',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Code+Red`,
    language: 'English',
    genres: ['Thriller', 'Spy'],
    director: 'Joe Wright',
    rating: 8.4,
    description: 'High-stakes espionage thriller across European capitals',
  },
];

// Popular Series
export const POPULAR_SERIES: ContentItem[] = [
  {
    id: 'popSeries-1',
    title: 'Crown & Kingdom',
    type: 'series',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Crown+Kingdom`,
    language: 'English',
    genres: ['Drama', 'Historical'],
    rating: 8.6,
    description: 'A sweeping historical drama spanning three decades',
  },
  {
    id: 'popSeries-2',
    title: 'The Algorithm',
    type: 'series',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Algorithm`,
    language: 'English',
    genres: ['Tech Thriller', 'Drama'],
    rating: 8.3,
    description: 'Inside the minds of tech founders building the next big thing',
  },
  {
    id: 'popSeries-3',
    title: 'Mumbai Nights',
    type: 'series',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Mumbai+Nights`,
    language: 'Hindi',
    genres: ['Crime', 'Action'],
    rating: 8.1,
    description: 'Cops vs criminals in modern-day Mumbai',
  },
  {
    id: 'popSeries-4',
    title: 'Starlight Academy',
    type: 'series',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Starlight+Academy`,
    language: 'English',
    genres: ['Fantasy', 'Coming-of-Age'],
    rating: 7.9,
    description: 'Magic, friendship, and adventure at an elite academy',
  },
  {
    id: 'popSeries-5',
    title: 'The Diplomat',
    type: 'series',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Diplomat`,
    language: 'English',
    genres: ['Political Thriller', 'Drama'],
    rating: 8.2,
    description: 'High-stakes international negotiations and intrigue',
  },
  {
    id: 'popSeries-6',
    title: 'Love in Translation',
    type: 'series',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Love+Translation`,
    language: 'Multilingual',
    genres: ['Romance', 'Comedy'],
    rating: 7.7,
    description: 'Romance blooms across language barriers in Paris',
  },
];

// Famous Directors
export const FAMOUS_DIRECTORS: ContentItem[] = [
  {
    id: 'director-1',
    title: 'Christopher Nolan',
    type: 'director',
    posterUrl: `${POSTER_BASE}?text=Nolan`,
    description: 'Master of mind-bending sci-fi and intricate narratives',
  },
  {
    id: 'director-2',
    title: 'Greta Gerwig',
    type: 'director',
    posterUrl: `${POSTER_BASE}?text=Gerwig`,
    description: 'Visionary filmmaker known for intimate character studies',
  },
  {
    id: 'director-3',
    title: 'Bong Joon-ho',
    type: 'director',
    posterUrl: `${POSTER_BASE}?text=Bong`,
    description: 'Genre-defying auteur blending drama, thriller, and social commentary',
  },
  {
    id: 'director-4',
    title: 'Denis Villeneuve',
    type: 'director',
    posterUrl: `${POSTER_BASE}?text=Villeneuve`,
    description: 'Epic world-builder creating immersive cinematic experiences',
  },
  {
    id: 'director-5',
    title: 'Ava DuVernay',
    type: 'director',
    posterUrl: `${POSTER_BASE}?text=DuVernay`,
    description: 'Powerful storyteller highlighting untold narratives',
  },
  {
    id: 'director-6',
    title: 'Yorgos Lanthimos',
    type: 'director',
    posterUrl: `${POSTER_BASE}?text=Lanthimos`,
    description: 'Provocative filmmaker pushing boundaries of cinema',
  },
];

// Award-Winning Content
export const AWARD_WINNING: ContentItem[] = [
  {
    id: 'award-1',
    title: 'The Grand Symphony',
    type: 'movie',
    year: 2024,
    posterUrl: `${POSTER_BASE}?text=Symphony`,
    language: 'English',
    genres: ['Drama', 'Music'],
    rating: 8.8,
    description: '2024 Golden Globe winner for Best Drama Film',
  },
  {
    id: 'award-2',
    title: 'Northern Lights',
    type: 'series',
    year: 2024,
    posterUrl: `${POSTER_BASE}?text=Lights`,
    language: 'Swedish',
    genres: ['Drama', 'Thriller'],
    rating: 8.5,
    description: 'Emmy winner for Outstanding Limited Series',
  },
  {
    id: 'award-3',
    title: 'The Hand of Destiny',
    type: 'movie',
    year: 2024,
    posterUrl: `${POSTER_BASE}?text=Destiny`,
    language: 'Mandarin',
    genres: ['Fantasy', 'Action'],
    rating: 8.3,
    description: 'BAFTA winner for Best Cinematography',
  },
  {
    id: 'award-4',
    title: 'Echoes of Home',
    type: 'movie',
    year: 2024,
    posterUrl: `${POSTER_BASE}?text=Echoes`,
    language: 'Hindi',
    genres: ['Drama', 'Family'],
    rating: 8.6,
    description: 'National Film Award winner in multiple categories',
  },
  {
    id: 'award-5',
    title: 'Silent Screams',
    type: 'series',
    year: 2024,
    posterUrl: `${POSTER_BASE}?text=Screams`,
    language: 'English',
    genres: ['Crime', 'Drama'],
    rating: 8.4,
    description: 'Peabody Award winner for documentary excellence',
  },
  {
    id: 'award-6',
    title: 'Tokyo Stories',
    type: 'movie',
    year: 2024,
    posterUrl: `${POSTER_BASE}?text=Tokyo`,
    language: 'Japanese',
    genres: ['Drama', 'Romance'],
    rating: 8.2,
    description: 'Cannes Film Festival Palme d\'Or winner',
  },
];

// Regional Favorites
export const REGIONAL_FAVORITES: ContentItem[] = [
  {
    id: 'regional-1',
    title: 'Bollywood Dreams',
    type: 'movie',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Bollywood`,
    language: 'Hindi',
    genres: ['Romance', 'Drama', 'Music'],
    rating: 7.9,
    description: 'Hindi cinema at its finest - passion, music, and emotion',
  },
  {
    id: 'regional-2',
    title: 'K-Wave',
    type: 'series',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=K-Wave`,
    language: 'Korean',
    genres: ['Drama', 'Romance'],
    rating: 8.1,
    description: 'Korean romance series phenomenon sweeping the globe',
  },
  {
    id: 'regional-3',
    title: 'Spanish Passion',
    type: 'movie',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Spanish`,
    language: 'Spanish',
    genres: ['Drama', 'Thriller'],
    rating: 8.0,
    description: 'Passion and intrigue from the Iberian Peninsula',
  },
  {
    id: 'regional-4',
    title: 'Anime Renaissance',
    type: 'series',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Anime`,
    language: 'Japanese',
    genres: ['Anime', 'Action', 'Adventure'],
    rating: 8.3,
    description: 'Best of Japanese anime storytelling',
  },
  {
    id: 'regional-5',
    title: 'Telegu Tales',
    type: 'movie',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Telegu`,
    language: 'Telugu',
    genres: ['Action', 'Drama'],
    rating: 7.8,
    description: 'Telugu cinema - bold action and gripping narratives',
  },
  {
    id: 'regional-6',
    title: 'Tarantino Homage',
    type: 'movie',
    year: 2025,
    posterUrl: `${POSTER_BASE}?text=Tarantino`,
    language: 'Portuguese',
    genres: ['Thriller', 'Crime'],
    rating: 8.2,
    description: 'Brazilian crime thriller inspired by global masters',
  },
];

// Export all sections
export const CONTENT_SECTIONS: ContentSection[] = [
  {
    id: 'popular-movies',
    title: '🍿 Popular Movies',
    description: 'Currently trending films everyone is watching',
    items: POPULAR_MOVIES,
  },
  {
    id: 'popular-series',
    title: '📺 Popular Series',
    description: 'Binge-worthy shows dominating the streaming charts',
    items: POPULAR_SERIES,
  },
  {
    id: 'famous-directors',
    title: '🎬 Famous Directors',
    description: 'Master filmmakers and their signature styles',
    items: FAMOUS_DIRECTORS,
  },
  {
    id: 'award-winning',
    title: '🏆 Award-Winning Content',
    description: 'Critically acclaimed and award-winning titles',
    items: AWARD_WINNING,
  },
  {
    id: 'regional-favorites',
    title: '🌍 Regional Favorites',
    description: 'Best content from around the world',
    items: REGIONAL_FAVORITES,
  },
];
