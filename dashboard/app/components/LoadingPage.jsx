import React from "react";
import { SkeletonCard, SkeletonText, SkeletonImage } from "./Skeleton";

/**
 * LoadingPage - A full-page skeleton loading state
 * Used while page data is being fetched
 */

export function LoadingPage({ title = "Loading", subtitle = "" }) {
  return (
    <div className="loading-page min-h-screen flex items-center justify-center bg-background p-8">
      <div className="flex flex-col items-center gap-6 max-w-md">
        <SkeletonImage
          style={{
            width: 80,
            height: 80,
            marginBottom: 24,
          }}
        />
        <SkeletonText
          lines={3}
          style={{
            textAlign: "center",
          }}
        />
        {subtitle && (
          <SkeletonText
            lines={2}
            style={{
              color: "var(--muted-foreground)",
              width: "60%",
              margin: "0 auto",
            }}
          />
        )}
        <div
          className="mt-8 flex gap-3"
        >
          <SkeletonText lines={1} style={{ width: "80px" }} />
          <SkeletonText lines={1} style={{ width: "60px" }} />
          <SkeletonText lines={1} style={{ width: "40px" }} />
        </div>
      </div>
    </div>
  );
}

/**
 * SkeletonGrid - Loading state for BentoGrid
 */

export function SkeletonGrid({ columns = 3, gap = 16 }) {
  return (
    <div
      className="skeleton-grid"
      style={{
        display: "grid",
        gridTemplateColumns: `repeat(${columns}, 1fr)`,
        gap: `${gap}px`,
        marginTop: "24px",
      }}
    >
      {[Array(6)].map((_, i) => (
        <SkeletonCard key={i} style={{ height: "120px" }} />
      ))}
    </div>
  );
}

/**
 * SkeletonRadialGauge - Loading state for gauges
 */

export function SkeletonRadialGauge({ value = 0 }) {
  return (
    <div className="skeleton-gauge-card">
      <svg width={110} height={110} style={{ transform: "rotate(-90deg)" }}>
        <circle
          cx={55}
          cy={55}
          r={40}
          stroke="var(--border)"
          strokeWidth="10"
          fill="none"
        />
        <circle
          cx={55}
          cy={55}
          r={40}
          stroke="var(--bg-card)"
          strokeWidth="10"
          fill="none"
          strokeDasharray={62.83}
          style={{
            strokeDashoffset: 62.83,
            transform: "rotate(-90deg)",
          }}
        />
      </svg>
      <div
        className="skeleton-numbers"
        style={{
          marginTop: "12px",
          textAlign: "center",
        }}
      >
        <div className="skeleton-line" style={{ height: "12px", marginBottom: "4px" }} />
        <div className="skeleton-line" style={{ height: "12px", marginBottom: "4px" }} />
      </div>
    </div>
  );
}