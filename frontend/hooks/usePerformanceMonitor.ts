/**
 * Hook for monitoring component performance
 */

import { useEffect, useRef } from 'react';
import { InteractionManager } from 'react-native';

interface PerformanceMetrics {
  renderCount: number;
  averageRenderTime: number;
  lastRenderTime: number;
  mountTime: number;
}

export function usePerformanceMonitor(componentName: string, enabled: boolean = __DEV__) {
  const renderCountRef = useRef(0);
  const renderTimesRef = useRef<number[]>([]);
  const startTimeRef = useRef(Date.now());
  const mountTimeRef = useRef<number | null>(null);

  useEffect(() => {
    if (!enabled) return;

    // Record mount time
    if (mountTimeRef.current === null) {
      mountTimeRef.current = Date.now() - startTimeRef.current;
      
      if (__DEV__) {
        console.log(`🚀 ${componentName} mounted in ${mountTimeRef.current}ms`);
      }
    }

    // Record render time
    const renderTime = Date.now() - startTimeRef.current;
    renderCountRef.current++;
    renderTimesRef.current.push(renderTime);

    // Keep only last 100 render times
    if (renderTimesRef.current.length > 100) {
      renderTimesRef.current.shift();
    }

    // Log every 10 renders in development
    if (__DEV__ && renderCountRef.current % 10 === 0) {
      const avgRenderTime =
        renderTimesRef.current.reduce((a, b) => a + b, 0) / renderTimesRef.current.length;

      console.log(
        `⚡ ${componentName} - ` +
        `${renderCountRef.current} renders, ` +
        `avg: ${avgRenderTime.toFixed(2)}ms, ` +
        `last: ${renderTime}ms`
      );
    }

    startTimeRef.current = Date.now();
  });

  return useEffect(() => {
    if (!enabled) return;

    return () => {
      // Log unmount
      if (__DEV__) {
        const avgRenderTime =
          renderTimesRef.current.length > 0
            ? renderTimesRef.current.reduce((a, b) => a + b, 0) / renderTimesRef.current.length
            : 0;

        console.log(
          `👋 ${componentName} unmounted - ` +
          `${renderCountRef.current} total renders, ` +
          `avg: ${avgRenderTime.toFixed(2)}ms`
        );
      }
    };
  }, [componentName, enabled]);
}

/**
 * Hook for measuring async operation performance
 */
export function useAsyncPerformance(operationName: string) {
  const startTime = useRef<number>(0);

  const start = () => {
    startTime.current = Date.now();
  };

  const end = () => {
    const duration = Date.now() - startTime.current;
    
    if (__DEV__) {
      console.log(`⏱️ ${operationName}: ${duration}ms`);
    }

    return duration;
  };

  return { start, end };
}

/**
 * Hook for FPS monitoring
 */
export function useFPSMonitor(enabled: boolean = __DEV__) {
  useEffect(() => {
    if (!enabled) return;

    let frameCount = 0;
    let lastTime = Date.now();
    let rafId: number;

    const measureFPS = () => {
      frameCount++;
      const now = Date.now();
      const elapsed = now - lastTime;

      // Log FPS every second
      if (elapsed >= 1000) {
        const fps = Math.round((frameCount * 1000) / elapsed);
        
        if (__DEV__) {
          const emoji = fps >= 55 ? '✅' : fps >= 45 ? '⚠️' : '❌';
          console.log(`${emoji} FPS: ${fps}`);
        }

        frameCount = 0;
        lastTime = now;
      }

      rafId = requestAnimationFrame(measureFPS);
    };

    rafId = requestAnimationFrame(measureFPS);

    return () => {
      cancelAnimationFrame(rafId);
    };
  }, [enabled]);
}

/**
 * Hook for interaction delay measurement
 */
export function useInteractionDelay(taskName: string, enabled: boolean = __DEV__) {
  const start = () => {
    if (!enabled) return;

    const startTime = Date.now();

    InteractionManager.runAfterInteractions(() => {
      const delay = Date.now() - startTime;
      
      if (__DEV__) {
        console.log(`🎯 ${taskName} interaction delay: ${delay}ms`);
      }
    });
  };

  return { start };
}

