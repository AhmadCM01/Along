"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Wordmark } from "@/components/brand/Wordmark";
import { useAlongTrip } from "@/context/AlongTripContext";
import { PodNavIcon, SteeringNavIcon, RadarNavIcon } from "@/components/icons/AlongIcons";

export interface HeaderProps {
  activeLocale?: "en" | "pcm" | "ha";
  onChangeLocale?: (locale: "en" | "pcm" | "ha") => void;
  activeShareToken?: string | null;
  onToggleBehindTheScenes?: () => void;
  behindTheScenesOpen?: boolean;
}

export function Header({ activeShareToken }: HeaderProps) {
  const pathname = usePathname();
  const trip = useAlongTrip();
  const [theme, setTheme] = useState<"light" | "dark">("light");

  useEffect(() => {
    try {
      localStorage.removeItem("along-theme");
      localStorage.removeItem("along-theme-v2");
      const params = new URLSearchParams(window.location.search);
      const urlTheme = params.get("theme");
      const stored = localStorage.getItem("along-theme-v3");
      const activeTheme = (urlTheme === "dark" || urlTheme === "light") ? urlTheme : (stored === "dark" ? "dark" : "light");
      setTheme(activeTheme);
      document.documentElement.setAttribute("data-theme", activeTheme);
    } catch {
      setTheme("light");
      document.documentElement.setAttribute("data-theme", "light");
    }
  }, []);

  // Reset any drawer state on route changes
  useEffect(() => {
    trip.setMultiRiderDrawerOpen(false);
    trip.setAiDrawerOpen(false);
  }, [pathname]);

  const toggleTheme = () => {
    const next = theme === "light" ? "dark" : "light";
    setTheme(next);
    document.documentElement.setAttribute("data-theme", next);
    try {
      localStorage.setItem("along-theme-v3", next);
    } catch {}
  };

  const realShareToken = activeShareToken || trip.activeShareToken || trip.currentQuote?.shareToken || "";
  const serverStage = trip.serverSnapshot?.stage || trip.journeyStage;
  const isBooked = Boolean(trip.currentQuote || realShareToken || (trip.serverSnapshot?.passengers && trip.serverSnapshot.passengers.length > 0));
  const isRiderBoarded = Boolean(
    trip.serverSnapshot?.passengers?.some((p) => (!p.simulated || p.display_name.includes("(you)")) && p.is_boarded) ||
    serverStage === "IN_TRANSIT" ||
    serverStage === "COMPLETED"
  );
  const isInTransit = serverStage === "IN_TRANSIT";
  const isCompleted = serverStage === "COMPLETED";

  const rideDone = isBooked;
  const driverOtpDone = isRiderBoarded;
  const liveCorridorActive = isInTransit;
  const liveCorridorDone = isCompleted;

  const isRideActive = pathname === "/";
  const isDriverActive = pathname === "/driver";
  const isCorridorActive = pathname.startsWith("/t/");

  return (
    <>
      <header
        className="along-main-header"
        style={{
          width: "100%",
          background: "var(--bg-surface)",
          borderBottom: "1px solid var(--border-subtle)",
          position: "sticky",
          top: 0,
          zIndex: 40,
        }}
      >
        <div
          className="along-header-inner"
          style={{
            maxWidth: 1280,
            margin: "0 auto",
            padding: "0 16px",
            height: 56,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: 12,
          }}
        >
          {/* Logo on Left */}
          <div style={{ display: "flex", alignItems: "center", gap: 10, flexShrink: 0 }}>
            <Link href="/" aria-label="Along Home" style={{ textDecoration: "none", display: "inline-flex", alignItems: "center" }}>
              <Wordmark size="md" />
            </Link>
          </div>

          {/* Desktop Navigation: Up to 5 inline links */}
          <nav
            className="along-desktop-nav"
            style={{
              display: "flex",
              alignItems: "center",
              background: "var(--bg-paper)",
              border: "1px solid var(--border-subtle)",
              borderRadius: "var(--radius-chip)",
              padding: 3,
              gap: 4,
            }}
            aria-label="Main Navigation"
          >
            {/* 1. Ride */}
            <Link
              href="/"
              style={{
                padding: "6px 14px",
                borderRadius: "var(--radius-chip)",
                fontSize: 13,
                fontWeight: isRideActive ? 700 : 600,
                background: isRideActive ? "var(--brand-primary)" : "transparent",
                color: isRideActive ? "#FFFFFF" : "var(--text-muted)",
                transition: "all 150ms ease",
                textDecoration: "none",
                display: "inline-flex",
                alignItems: "center",
                gap: 6,
              }}
            >
              <PodNavIcon size={15} color={isRideActive ? "#FFFFFF" : "currentColor"} />
              <span>Ride</span>
              {rideDone && !isRideActive && (
                <span style={{ fontSize: 11, color: "var(--brand-primary)" }}>✓</span>
              )}
            </Link>

            {/* 2. Driver OTP */}
            {isBooked ? (
              <Link
                href="/driver"
                style={{
                  padding: "6px 14px",
                  borderRadius: "var(--radius-chip)",
                  fontSize: 13,
                  fontWeight: isDriverActive ? 700 : 600,
                  background: isDriverActive ? "var(--brand-primary)" : "transparent",
                  color: isDriverActive ? "#FFFFFF" : "var(--text-muted)",
                  transition: "all 150ms ease",
                  textDecoration: "none",
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 6,
                }}
              >
                <SteeringNavIcon size={15} color={isDriverActive ? "#FFFFFF" : "currentColor"} />
                <span>Driver OTP</span>
                {driverOtpDone && !isDriverActive && (
                  <span style={{ fontSize: 11, color: "var(--brand-primary)" }}>✓</span>
                )}
              </Link>
            ) : (
              <span
                aria-disabled="true"
                title="Available after you book"
                style={{
                  padding: "6px 14px",
                  borderRadius: "var(--radius-chip)",
                  fontSize: 13,
                  fontWeight: 500,
                  color: "var(--text-muted)",
                  opacity: 0.45,
                  cursor: "not-allowed",
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 6,
                  pointerEvents: "none",
                }}
              >
                <SteeringNavIcon size={15} color="currentColor" />
                <span>Driver OTP</span>
              </span>
            )}

            {/* 3. Live corridor */}
            {isBooked ? (
              <Link
                href={realShareToken ? `/t/${realShareToken}` : "/driver"}
                style={{
                  padding: "6px 14px",
                  borderRadius: "var(--radius-chip)",
                  fontSize: 13,
                  fontWeight: isCorridorActive ? 700 : 600,
                  background: isCorridorActive ? "var(--brand-primary)" : "transparent",
                  color: isCorridorActive ? "#FFFFFF" : "var(--text-muted)",
                  transition: "all 150ms ease",
                  textDecoration: "none",
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 6,
                }}
              >
                <RadarNavIcon size={15} color={isCorridorActive ? "#FFFFFF" : "currentColor"} />
                <span>Live corridor</span>
                {liveCorridorDone && !isCorridorActive && (
                  <span style={{ fontSize: 11, color: "var(--brand-primary)" }}>✓</span>
                )}
                {liveCorridorActive && !liveCorridorDone && !isCorridorActive && (
                  <span
                    style={{
                      width: 7,
                      height: 7,
                      borderRadius: "50%",
                      background: "var(--brand-primary)",
                    }}
                  />
                )}
              </Link>
            ) : (
              <span
                aria-disabled="true"
                title="Available after you book"
                style={{
                  padding: "6px 14px",
                  borderRadius: "var(--radius-chip)",
                  fontSize: 13,
                  fontWeight: 500,
                  color: "var(--text-muted)",
                  opacity: 0.45,
                  cursor: "not-allowed",
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 6,
                  pointerEvents: "none",
                }}
              >
                <RadarNavIcon size={15} color="currentColor" />
                <span>Live corridor</span>
              </span>
            )}
          </nav>

          {/* Right Area: Theme Toggle (44px) */}
          <div style={{ display: "flex", alignItems: "center", gap: 8, flexShrink: 0 }}>
            {/* Theme Toggle (44px touch target) */}
            <button
              type="button"
              onClick={toggleTheme}
              style={{
                width: 44,
                height: 44,
                minWidth: 44,
                minHeight: 44,
                display: "inline-flex",
                alignItems: "center",
                justifyContent: "center",
                background: "var(--bg-paper)",
                border: "1px solid var(--border-subtle)",
                borderRadius: "50%",
                color: "var(--text-ink)",
                fontSize: 17,
                cursor: "pointer",
                transition: "transform 150ms ease",
              }}
              aria-label={theme === "light" ? "Switch to dark mode" : "Switch to light mode"}
              title={theme === "light" ? "Switch to dark mode" : "Switch to light mode"}
            >
              {theme === "light" ? "☾" : "☼"}
            </button>
          </div>
        </div>

        <style jsx>{`
          @media (max-width: 767px) {
            .along-desktop-nav {
              display: none !important;
            }
          }
        `}</style>
      </header>
    </>
  );
}
