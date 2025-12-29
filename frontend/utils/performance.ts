/**
 * Performance utilities and optimization helpers
 */

import { useRef, useEffect, useCallback, DependencyList } from 'react';
import { InteractionManager } from 'react-native';

/**
 * Debounce function
 * Delays execution until after wait milliseconds have elapsed
 */
export function debounce<T extends (...args: any[]) => any>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: NodeJS.Timeout | null = null;

  return function executedFunction(...args: Parameters<T>) {
    const later = () => {
      timeout = null;
      func(...args);
    };

    if (timeout) {
      clearTimeout(timeout);
    }
    timeout = setTimeout(later, wait);
  };
}

/**
 * Throttle function
 * Ensures function is called at most once per specified time period
 */
export function throttle<T extends (...args: any[]) => any>(
  func: T,
  limit: number
): (...args: Parameters<T>) => void {
  let inThrottle: boolean;

  return function executedFunction(...args: Parameters<T>) {
    if (!inThrottle) {
      func(...args);
      inThrottle = true;
      setTimeout(() => (inThrottle = false), limit);
    }
  };
}

/**
 * Hook for debounced value
 */
export function useDebounce<T>(value: T, delay: number): T {
  const [debouncedValue, setDebouncedValue] = React.useState(value);

  React.useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    return () => {
      clearTimeout(handler);
    };
  }, [value, delay]);

  return debouncedValue;
}

/**
 * Hook for debounced callback
 */
export function useDebouncedCallback<T extends (...args: any[]) => any>(
  callback: T,
  delay: number,
  deps: DependencyList = []
): (...args: Parameters<T>) => void {
  const timeoutRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    return () => {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current);
      }
    };
  }, []);

  return useCallback(
    (...args: Parameters<T>) => {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current);
      }

      timeoutRef.current = setTimeout(() => {
        callback(...args);
      }, delay);
    },
    [callback, delay, ...deps]
  );
}

/**
 * Hook for throttled callback
 */
export function useThrottledCallback<T extends (...args: any[]) => any>(
  callback: T,
  delay: number,
  deps: DependencyList = []
): (...args: Parameters<T>) => void {
  const lastRun = useRef(Date.now());

  return useCallback(
    (...args: Parameters<T>) => {
      if (Date.now() - lastRun.current >= delay) {
        callback(...args);
        lastRun.current = Date.now();
      }
    },
    [callback, delay, ...deps]
  );
}

/**
 * Run task after interactions complete
 * Useful for deferring heavy operations
 */
export function runAfterInteractions(callback: () => void): void {
  InteractionManager.runAfterInteractions(callback);
}

/**
 * Hook to run effect after interactions
 */
export function useAfterInteractions(callback: () => void, deps: DependencyList = []): void {
  useEffect(() => {
    const task = InteractionManager.runAfterInteractions(callback);
    return () => task.cancel();
  }, deps);
}

/**
 * Batch multiple state updates
 */
export function batchUpdates(callback: () => void): void {
  // React 18 automatically batches updates
  callback();
}

/**
 * Performance mark for measuring
 */
export class PerformanceMonitor {
  private marks: Map<string, number> = new Map();

  mark(name: string): void {
    this.marks.set(name, Date.now());
  }

  measure(name: string, startMark: string): number {
    const start = this.marks.get(startMark);
    if (!start) {
      console.warn(`Start mark "${startMark}" not found`);
      return 0;
    }

    const duration = Date.now() - start;
    
    if (__DEV__) {
      console.log(`⏱️ ${name}: ${duration}ms`);
    }

    return duration;
  }

  clear(name?: string): void {
    if (name) {
      this.marks.delete(name);
    } else {
      this.marks.clear();
    }
  }
}

// Singleton instance
export const performanceMonitor = new PerformanceMonitor();

/**
 * Memoize expensive computations
 */
export function memoize<T extends (...args: any[]) => any>(fn: T): T {
  const cache = new Map<string, ReturnType<T>>();

  return ((...args: Parameters<T>) => {
    const key = JSON.stringify(args);
    
    if (cache.has(key)) {
      return cache.get(key)!;
    }

    const result = fn(...args);
    cache.set(key, result);
    
    return result;
  }) as T;
}

/**
 * Get optimized FlatList props
 */
export const getOptimizedFlatListProps = () => ({
  removeClippedSubviews: true, // Unmount components outside viewport
  maxToRenderPerBatch: 10, // Number of items rendered per batch
  updateCellsBatchingPeriod: 50, // Delay between batches (ms)
  initialNumToRender: 10, // Items rendered initially
  windowSize: 5, // Number of screens to render (above + below)
  getItemLayout: (data: any, index: number) => ({
    length: 100, // Estimated item height
    offset: 100 * index,
    index,
  }),
});

/**
 * Optimize image loading
 */
export const getOptimizedImageProps = () => ({
  cachePolicy: 'memory-disk' as const,
  priority: 'high' as const,
  contentFit: 'cover' as const,
  transition: 200,
});

/**
 * Check if operation is too frequent
 */
export class FrequencyChecker {
  private lastExecutionTimes: Map<string, number> = new Map();
  private readonly minInterval: number;

  constructor(minIntervalMs: number = 100) {
    this.minInterval = minIntervalMs;
  }

  canExecute(operationId: string): boolean {
    const now = Date.now();
    const lastTime = this.lastExecutionTimes.get(operationId);

    if (!lastTime || now - lastTime >= this.minInterval) {
      this.lastExecutionTimes.set(operationId, now);
      return true;
    }

    return false;
  }

  reset(operationId?: string): void {
    if (operationId) {
      this.lastExecutionTimes.delete(operationId);
    } else {
      this.lastExecutionTimes.clear();
    }
  }
}

/**
 * Lazy evaluate heavy computations
 */
export function lazy<T>(factory: () => T): () => T {
  let value: T | undefined;
  let computed = false;

  return () => {
    if (!computed) {
      value = factory();
      computed = true;
    }
    return value!;
  };
}

/**
 * Request idle callback for non-urgent tasks
 */
export function requestIdleCallback(
  callback: () => void,
  options?: { timeout?: number }
): void {
  if ('requestIdleCallback' in global) {
    (global as any).requestIdleCallback(callback, options);
  } else {
    // Fallback for environments without requestIdleCallback
    setTimeout(callback, 1);
  }
}

/**
 * Measure component render time
 */
export function useRenderTime(componentName: string): void {
  const renderCountRef = useRef(0);
  const startTimeRef = useRef(Date.now());

  useEffect(() => {
    renderCountRef.current++;
    const renderTime = Date.now() - startTimeRef.current;
    
    if (__DEV__ && renderCountRef.current % 10 === 0) {
      console.log(
        `⚡ ${componentName} - ${renderCountRef.current} renders, last: ${renderTime}ms`
      );
    }
    
    startTimeRef.current = Date.now();
  });
}

import React from 'react';

/**
 * Equality check for React.memo
 */
export const shallowEqual = (prev: any, next: any): boolean => {
  if (Object.keys(prev).length !== Object.keys(next).length) {
    return false;
  }

  for (const key in prev) {
    if (prev[key] !== next[key]) {
      return false;
    }
  }

  return true;
};

