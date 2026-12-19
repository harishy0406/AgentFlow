import React from "react";

/**
 * Skeleton Loading Component - Modern animated skeleton patterns
 * Uses CSS variables for dark/light mode support
 */

export function SkeletonCard({ className = "", style = {} }) {
  return (
    <div
      className={`skeleton-card ${className}`}
      style={{
        borderRadius: "16px",
        overflow: "hidden",
        ...style
      }}
    >
      <div
        className="skeleton-shimmer"
        style={{
          width: "100%",
          aspectRatio: "1/1.2",
          backgroundColor: "var(--bg-card)",
        }}
      >
        <div className="skeleton-body" style={{ width: "70%", margin: "12px auto" }} />
        <div
          className="skeleton-footer"
          style={{ width: "50%", margin: "8px auto" }}
        />
      </div>
    </div>
  );
}

export function SkeletonText({ className = "", style = {}, lines = 3 }) {
  return (
    <div
      className={`skeleton-text ${className}`}
      style={{
        ...style,
        width: "100%",
      }}
    >
      {[Array(lines)].map((_, i) => (
        <div
          key={i}
          className="skeleton-line"
          style={{
            height: "16px",
            marginBottom: "8px",
            borderRadius: "4px",
            animation: "shimmer 2s ease-in-out infinite",
          }}
        />
      ))}
    </div>
  );
}

export function SkeletonImage({ className = "", style = {} }) {
  return (
    <div
      className={`skeleton-image ${className}`}
      style={{
        ...style,
        borderRadius: "8px",
        width: "100%",
        aspectRatio: "16/9",
      }}
    >
      <div
        className="skeleton-shimmer"
        style={{
          width: "100%",
          height: "100%",
          backgroundColor: "var(--bg-card)",
        }}
      />
    </div>
  );
}

export function SkeletonRadialGauge({ value = 0, className = "", style = {} }) {
  return (
    <div className={`skeleton-gauge ${className}`} style={style}>
      <div
        className="skelectric-arc"
        style={{
          stroke: "var(--border)",
          strokeWidth: "10px",
        }}
      />
      <div
        className="skeleton-numbers"
        style={{
          width: "60%",
          margin: "auto",
        }}
      >
        <div className="skeleton-line" style={{ height: "12px", marginBottom: "4px" }} />
        <div className="skeleton-line" style={{ height: "12px", marginBottom: "4px" }} />
      </div>
    </div>
  );
}

/* Global keyframe for shimmer effect */
export const skeletonKeyframes = `
  @keyframes shimmer {
    0% {
      background-position: -468px center;
    }
    100% {
      background-position: 468px center;
    }
  }
`;

// Add the keyframe styles to the document
export function addSkeletonStyles() {
  const styleEl = document.createElement("style");
  styleEl.textContent = skeletonKeyframes;
  document.head.appendChild(styleEl);
  return styleEl;
}