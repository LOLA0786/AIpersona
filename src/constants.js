import { useState } from "react";

// Color constants
export const RISK_COLOR = (score) =>
  score < 40 ? "#00C896" : score < 65 ? "#F5A623" : "#E8445A";

export const INTENT_COLOR = (score) =>
  score > 75 ? "#00C896" : score > 50 ? "#F5A623" : "#E8445A";

export const CREDIT_COLORS = {
  "A+": "#00C896",
  "A": "#2ECC71",
  "A-": "#52D68A",
  "B+": "#F5A623",
  "B": "#E8A020",
  "B-": "#E07010",
  "C": "#E8445A",
};
