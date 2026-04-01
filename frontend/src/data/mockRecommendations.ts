/**
 * Mock Recommendation Data
 *
 * Contains sample recommendations with explanations and platform information.
 * Used for development and testing of the results page.
 */

import { Recommendation, Movie, StreamingService, ContentRating } from '@/types';

// Mock streaming services
const NETFLIX: StreamingService = {
  name: 'Netflix',
  logo: '🎬',
  url: 'https://netflix.com',
  region: 'US',
};

const PRIME: StreamingService = {
  name: 'Prime Video',
  logo: '▶️',
  url: 'https://primevideo.com',
  region: 'US',
};

const DISNEY: StreamingService = {
  name: 'Disney+',
  logo: '✨',
  url: 'https://disneyplus.com',
  region: 'US',
};

const HULU: StreamingService = {
  name: 'Hulu',
  logo: '📺',
  url: 'https://hulu.com',
  region: 'US',
};

const HBO: StreamingService = {
  name: 'HBO Max',
  logo: '🎭',
  url: 'https://hbomax.com',
  region: 'US',
};

// Mock movies
const MOVIES: Movie[] = [
  {
    id: 'movie-1',
    title: 'The Shawshank Redemption',
    description:
      'Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.',
    year: 1994,
    runtime: 142,
    posterUrl: 'https://via.placeholder.com/300x450?text=Shawshank+Redemption',
    backdropUrl: 'https://via.placeholder.com/1280x720?text=Shawshank+Redemption',
    genres: ['Drama', 'Crime'],
    rating: 9.3,
    contentRating: 'R' as ContentRating,
    directors: ['Frank Darabont'],
    cast: ['Tim Robbins', 'Morgan Freeman'],
    language: 'English',
    availableOn: [NETFLIX, PRIME],
    imdbId: 'tt0111161',
    metadata: { plot: 'Prison drama', themes: ['redemption', 'friendship'] },
  },
  {
    id: 'movie-2',
    title: 'Inception',
    description:
      'A skilled thief who steals corporate secrets through the use of dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O.',
    year: 2010,
    runtime: 148,
    posterUrl: 'https://via.placeholder.com/300x450?text=Inception',
    backdropUrl: 'https://via.placeholder.com/1280x720?text=Inception',
    genres: ['Sci-Fi', 'Thriller', 'Action'],
    rating: 8.8,
    contentRating: 'PG-13' as ContentRating,
    directors: ['Christopher Nolan'],
    cast: ['Leonardo DiCaprio', 'Marion Cotillard', 'Ellen Page'],
    language: 'English',
    availableOn: [NETFLIX, HBO],
    imdbId: 'tt1375666',
    metadata: { plot: 'Sci-fi heist', themes: ['dreams', 'reality'] },
  },
  {
    id: 'movie-3',
    title: 'Parasite',
    description:
      'Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.',
    year: 2019,
    runtime: 132,
    posterUrl: 'https://via.placeholder.com/300x450?text=Parasite',
    backdropUrl: 'https://via.placeholder.com/1280x720?text=Parasite',
    genres: ['Drama', 'Thriller'],
    rating: 8.6,
    contentRating: 'R' as ContentRating,
    directors: ['Bong Joon-ho'],
    cast: ['Song Kang-ho', 'Lee Sun-kyun', 'Cho Yeo-jeong'],
    language: 'Korean',
    availableOn: [NETFLIX, HULU],
    imdbId: 'tt6751668',
    metadata: { plot: 'Class drama', themes: ['inequality', 'deception'] },
  },
  {
    id: 'movie-4',
    title: 'The Dark Knight',
    description:
      'When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological tests.',
    year: 2008,
    runtime: 152,
    posterUrl: 'https://via.placeholder.com/300x450?text=Dark+Knight',
    backdropUrl: 'https://via.placeholder.com/1280x720?text=Dark+Knight',
    genres: ['Action', 'Crime', 'Drama'],
    rating: 9.0,
    contentRating: 'PG-13' as ContentRating,
    directors: ['Christopher Nolan'],
    cast: ['Christian Bale', 'Heath Ledger', 'Aaron Eckhart'],
    language: 'English',
    availableOn: [HBO, PRIME],
    imdbId: 'tt0468569',
    metadata: { plot: 'Superhero thriller', themes: ['morality', 'chaos'] },
  },
  {
    id: 'movie-5',
    title: 'Everything Everywhere All at Once',
    description:
      'An aging Chinese immigrant is swept up into an insane adventure, where she alone can save what she loves by connecting with the lives she could have lived.',
    year: 2022,
    runtime: 139,
    posterUrl: 'https://via.placeholder.com/300x450?text=Everything+Everywhere',
    backdropUrl: 'https://via.placeholder.com/1280x720?text=Everything+Everywhere',
    genres: ['Science Fiction', 'Fantasy', 'Comedy'],
    rating: 8.9,
    contentRating: 'R' as ContentRating,
    directors: ['Daniel Kwan', 'Daniel Sheinman'],
    cast: ['Michelle Yeoh', 'Stephanie Hsu', 'Ke Huy Quan'],
    language: 'English',
    availableOn: [NETFLIX, PRIME],
    imdbId: 'tt6745662',
    metadata: { plot: 'Multiverse adventure', themes: ['identity', 'family'] },
  },
  {
    id: 'movie-6',
    title: 'Dune',
    description:
      'Paul Atreides, a brilliant young man, must travel to the dangerous planet Arrakis to ensure the future of his family and people.',
    year: 2021,
    runtime: 156,
    posterUrl: 'https://via.placeholder.com/300x450?text=Dune',
    backdropUrl: 'https://via.placeholder.com/1280x720?text=Dune',
    genres: ['Science Fiction', 'Adventure', 'Drama'],
    rating: 8.0,
    contentRating: 'PG-13' as ContentRating,
    directors: ['Denis Villeneuve'],
    cast: ['Timothée Chalamet', 'Zendaya', 'Oscar Isaac'],
    language: 'English',
    availableOn: [HBO, PRIME],
    imdbId: 'tt1160419',
    metadata: { plot: 'Space epic', themes: ['destiny', 'power'] },
  },
  {
    id: 'movie-7',
    title: 'Knives Out',
    description:
      'A detective investigates the death of the patriarch of an eccentric, combative family in their sprawling mansion.',
    year: 2019,
    runtime: 130,
    posterUrl: 'https://via.placeholder.com/300x450?text=Knives+Out',
    backdropUrl: 'https://via.placeholder.com/1280x720?text=Knives+Out',
    genres: ['Crime', 'Comedy', 'Drama'],
    rating: 8.0,
    contentRating: 'PG-13' as ContentRating,
    directors: ['Rian Johnson'],
    cast: ['Daniel Craig', 'Ana de Armas', 'Chris Evans'],
    language: 'English',
    availableOn: [NETFLIX, DISNEY],
    imdbId: 'tt8946378',
    metadata: { plot: 'Mystery comedy', themes: ['deception', 'class'] },
  },
  {
    id: 'movie-8',
    title: 'Pulp Fiction',
    description:
      'The lives of two mob hitmen, a boxer, a gangster and his wife, and a pair of diner bandits intertwine in four tales of violence and redemption.',
    year: 1994,
    runtime: 154,
    posterUrl: 'https://via.placeholder.com/300x450?text=Pulp+Fiction',
    backdropUrl: 'https://via.placeholder.com/1280x720?text=Pulp+Fiction',
    genres: ['Crime', 'Drama'],
    rating: 8.9,
    contentRating: 'R' as ContentRating,
    directors: ['Quentin Tarantino'],
    cast: ['John Travolta', 'Uma Thurman', 'Samuel L. Jackson'],
    language: 'English',
    availableOn: [NETFLIX, HULU],
    imdbId: 'tt0110912',
    metadata: { plot: 'Crime drama', themes: ['redemption', 'violence'] },
  },
  {
    id: 'movie-9',
    title: 'Oppenheimer',
    description:
      'The story of American scientist J. Robert Oppenheimer and his role in the development of the atomic bomb during World War II.',
    year: 2023,
    runtime: 180,
    posterUrl: 'https://via.placeholder.com/300x450?text=Oppenheimer',
    backdropUrl: 'https://via.placeholder.com/1280x720?text=Oppenheimer',
    genres: ['Biography', 'Drama', 'History'],
    rating: 8.4,
    contentRating: 'R' as ContentRating,
    directors: ['Christopher Nolan'],
    cast: ['Cillian Murphy', 'Robert Downey Jr.', 'Emily Blunt'],
    language: 'English',
    availableOn: [NETFLIX, HBO],
    imdbId: 'tt15398776',
    metadata: { plot: 'Historical drama', themes: ['responsibility', 'power'] },
  },
  {
    id: 'movie-10',
    title: 'Spirited Away',
    description:
      'During her family\'s move to the suburbs, a sullen girl wanders into a world ruled by gods, witches, and spirits, and no one knows how to help her find the way home.',
    year: 2001,
    runtime: 125,
    posterUrl: 'https://via.placeholder.com/300x450?text=Spirited+Away',
    backdropUrl: 'https://via.placeholder.com/1280x720?text=Spirited+Away',
    genres: ['Animation', 'Fantasy', 'Adventure'],
    rating: 8.6,
    contentRating: 'PG' as ContentRating,
    directors: ['Hayao Miyazaki'],
    cast: ['Daveigh Chase', 'Suzanne Pleshette'],
    language: 'Japanese',
    availableOn: [NETFLIX, HBO],
    imdbId: 'tt0245429',
    metadata: { plot: 'Fantasy animation', themes: ['identity', 'courage'] },
  },
];

// Mock recommendations with explanations
export const MOCK_RECOMMENDATIONS: Recommendation[] = [
  {
    id: 'rec-1',
    movie: MOVIES[0],
    matchScore: 96,
    rank: 1,
    explanations: [
      {
        type: 'genre-match',
        text: 'You love Drama and Crime genres - this is a masterpiece in both',
        confidence: 0.98,
      },
      {
        type: 'rating-match',
        text: 'Highly rated (9.3/10) aligns with your preference for quality content',
        confidence: 0.95,
      },
      {
        type: 'similar-themes',
        text: 'Themes of redemption and human connection match your profile',
        confidence: 0.89,
      },
    ],
  },
  {
    id: 'rec-2',
    movie: MOVIES[1],
    matchScore: 94,
    rank: 2,
    explanations: [
      {
        type: 'genre-match',
        text: 'Sci-Fi and Thriller genres are top picks in your profile',
        confidence: 0.97,
      },
      {
        type: 'cast-crew',
        text: 'Directed by Christopher Nolan - known for intricate narratives you enjoy',
        confidence: 0.92,
      },
      {
        type: 'trend-match',
        text: 'Complex plot appeals to viewers with your psychometric profile',
        confidence: 0.88,
      },
    ],
  },
  {
    id: 'rec-3',
    movie: MOVIES[2],
    matchScore: 91,
    rank: 3,
    explanations: [
      {
        type: 'genre-match',
        text: 'Drama with thriller elements - perfect for your mood today',
        confidence: 0.93,
      },
      {
        type: 'similar-themes',
        text: 'Social commentary aligns with intellectual viewing preferences',
        confidence: 0.90,
      },
    ],
  },
  {
    id: 'rec-4',
    movie: MOVIES[3],
    matchScore: 89,
    rank: 4,
    explanations: [
      {
        type: 'genre-match',
        text: 'Action and Crime - your favorite genre combinations',
        confidence: 0.96,
      },
      {
        type: 'cast-crew',
        text: 'Christopher Nolan direction matches your viewing history',
        confidence: 0.91,
      },
    ],
  },
  {
    id: 'rec-5',
    movie: MOVIES[4],
    matchScore: 87,
    rank: 5,
    explanations: [
      {
        type: 'trend-match',
        text: 'Multi-narrative structure appeals to complex story lovers',
        confidence: 0.91,
      },
      {
        type: 'rating-match',
        text: 'Recent award-winning film matches quality preferences',
        confidence: 0.88,
      },
    ],
  },
  {
    id: 'rec-6',
    movie: MOVIES[5],
    matchScore: 85,
    rank: 6,
    explanations: [
      {
        type: 'genre-match',
        text: 'Science Fiction and Adventure genres in your preferences',
        confidence: 0.94,
      },
      {
        type: 'similar-themes',
        text: 'Epic narrative scale matches your viewing preferences',
        confidence: 0.86,
      },
    ],
  },
  {
    id: 'rec-7',
    movie: MOVIES[6],
    matchScore: 83,
    rank: 7,
    explanations: [
      {
        type: 'genre-match',
        text: 'Mystery and Comedy blend appeals to diverse taste',
        confidence: 0.92,
      },
      {
        type: 'rating-match',
        text: 'Well-crafted entertainment matches your standards',
        confidence: 0.85,
      },
    ],
  },
  {
    id: 'rec-8',
    movie: MOVIES[7],
    matchScore: 82,
    rank: 8,
    explanations: [
      {
        type: 'genre-match',
        text: 'Crime and Drama genres align with preferences',
        confidence: 0.93,
      },
      {
        type: 'cast-crew',
        text: 'Tarantino style matches your appreciation for bold narratives',
        confidence: 0.87,
      },
    ],
  },
  {
    id: 'rec-9',
    movie: MOVIES[8],
    matchScore: 80,
    rank: 9,
    explanations: [
      {
        type: 'genre-match',
        text: 'Biography and History interest based on profile',
        confidence: 0.88,
      },
      {
        type: 'cast-crew',
        text: 'Christopher Nolan + acclaimed cast matches taste',
        confidence: 0.89,
      },
    ],
  },
  {
    id: 'rec-10',
    movie: MOVIES[9],
    matchScore: 78,
    rank: 10,
    explanations: [
      {
        type: 'genre-match',
        text: 'Animation and Fantasy genres in viewing preferences',
        confidence: 0.86,
      },
      {
        type: 'similar-themes',
        text: 'Artistic storytelling appeals to creative thinkers',
        confidence: 0.82,
      },
    ],
  },
];

export const getRecommendationsByType = (
  type: 'movie' | 'series' | 'documentary',
  recommendations: Recommendation[] = MOCK_RECOMMENDATIONS
): Recommendation[] => {
  return recommendations.filter((rec) => {
    if (type === 'movie') return !rec.movie.genres.includes('Series');
    if (type === 'series') return rec.movie.genres.includes('Series');
    if (type === 'documentary') return rec.movie.genres.includes('Documentary');
    return true;
  });
};

export const filterByPlatforms = (
  recommendations: Recommendation[],
  userPlatforms: string[]
): Recommendation[] => {
  return recommendations.filter((rec) =>
    rec.movie.availableOn.some((service) =>
      userPlatforms.some((platform) => platform.toLowerCase() === service.name.toLowerCase())
    )
  );
};
