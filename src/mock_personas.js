import { useState, useEffect } from "react";

export const MOCK_PERSONAS = {
  "ABCDE1234F": {
    name: "Rahul Mehta",
    mobile: "98XXXXXXXX",
    age: 34,
    city: "Pune",
    segment: "Rising Professional",
    creditBand: "B+",
    incomeEstimate: "₹9–13L p.a.",
    riskScore: 68,
    intentScore: 82,
    productFit: ["Personal Loan", "EMI Card", "Consumer Durable Loan"],
    behaviorTags: [
      "Weekend Spender",
      "Tech-Savvy",
      "EMI-Comfortable",
      "Brand Conscious"
    ],
    outreachTiming: "Tue–Thu, 7–9 PM",
    channel: "WhatsApp > App Notification > Call",
    lifeStage: "Newly Married / First Home",
    nudge:
      "Highlight no-cost EMI for home appliances. Festive offer framing works best.",
    confidenceScore: 87
  },
  "XYZAB5678G": {
    name: "Priya Sharma",
    mobile: "91XXXXXXXX",
    age: 27,
    city: "Mumbai",
    segment: "Urban Millennial",
    creditBand: "A-",
    incomeEstimate: "₹6–9L p.a.",
    riskScore: 45,
    intentScore: 91,
    productFit: [
      "2-Wheeler Loan",
      "Personal Loan",
      "Bajaj Pay Later"
    ],
    behaviorTags: [
      "High Digital Engagement",
      "BNPL-User",
      "Travel-Intent",
      "Health-Conscious"
    ],
    outreachTiming: "Mon/Wed, 12–2 PM",
    channel: "Instagram Ad > Push Notification",
    lifeStage: "Independent / Career Growth Phase",
    nudge:
      "Frame around freedom & mobility. 2-wheeler EMI with instant disbursal angle.",
    confidenceScore: 92
  }
};
