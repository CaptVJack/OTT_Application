/**
 * Utility to detect weekday vs weekend for adaptive messaging
 */

export type DayType = 'weekday' | 'weekend';

/**
 * Determine if current day is weekday or weekend
 * 
 * @returns 'weekday' for Monday-Friday, 'weekend' for Saturday-Sunday
 */
export const getCurrentDayType = (): DayType => {
  const now = new Date();
  const dayOfWeek = now.getDay();
  
  // 0 = Sunday, 6 = Saturday
  return dayOfWeek === 0 || dayOfWeek === 6 ? 'weekend' : 'weekday';
};

/**
 * Get human-readable day info
 */
export const getDayInfo = () => {
  const now = new Date();
  const dayNames = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const dayName = dayNames[now.getDay()];
  const dayType = getCurrentDayType();
  
  return {
    dayName,
    dayType,
    isWeekend: dayType === 'weekend',
    isWeekday: dayType === 'weekday',
  };
};

/**
 * Get appropriate greeting based on day type
 */
export const getGreeting = (): string => {
  const { isWeekend } = getDayInfo();
  
  if (isWeekend) {
    return "You have time to relax this weekend. Let's find the perfect show for you.";
  } else {
    return "You're in the middle of your week. Let's find something perfect for your vibe right now.";
  }
};
