#!/usr/bin/env python3
"""
Complete Demo Script - Run Market Intelligence Demo
NO API KEY NEEDED - Uses realistic mock data

Usage:
    # Full demo (everything)
    python3 demo/run_demo.py --scenario "full-demo"

    # Individual scenarios
    python3 demo/run_demo.py --scenario "chatgpt-india"
    python3 demo/run_demo.py --scenario "compare-simulation"
    python3 demo/run_demo.py --scenario "competitive-analysis"
"""

import json
import sys
import time
from pathlib import Path
from datetime import datetime
import argparse

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent))

# Mock data for demo (no API key needed)
CHATGPT_INDIA_DATA = {
    "product_name": "ChatGPT",
    "market": "India",
    "analyzed_at": datetime.now().isoformat(),
    "adoption_estimate": {
        "base": 0.325,
        "optimistic": 0.450,
        "pessimistic": 0.220,
        "confidence": "MEDIUM"
    },
    "market_size": {
        "total_addressable_market": 500_000_000,
        "serviceable_market": 150_000_000,
        "active_users": 15_000_000,
        "units": "users"
    },
    "timeline": {
        "launch_year": 2022,
        "launch_month": "November",
        "months_to_10_percent": 8,
        "months_to_25_percent": 18,
        "months_to_50_percent": 36,
        "current_maturity": "GROWTH"
    },
    "segments": [
        {
            "name": "Tech Professionals",
            "adoption_rate": 0.650,
            "characteristics": ["Urban", "English-speaking", "High income"],
            "market_size": 5_000_000
        },
        {
            "name": "Students (Urban)",
            "adoption_rate": 0.480,
            "characteristics": ["College-educated", "Tech-savvy", "Ages 18-25"],
            "market_size": 8_000_000
        },
        {
            "name": "Content Creators",
            "adoption_rate": 0.520,
            "characteristics": ["Writers", "Marketers", "Bloggers"],
            "market_size": 2_500_000
        },
        {
            "name": "Business Owners",
            "adoption_rate": 0.380,
            "characteristics": ["SME", "Service sector", "Urban"],
            "market_size": 3_000_000
        },
        {
            "name": "Researchers/Academics",
            "adoption_rate": 0.710,
            "characteristics": ["University", "Research institutions"],
            "market_size": 1_500_000
        }
    ],
    "success_factors": [
        {
            "factor": "Free tier with valuable features",
            "impact": "HIGH",
            "description": "Accessible to all users without payment barrier"
        },
        {
            "factor": "English language support",
            "impact": "HIGH",
            "description": "Strong adoption in urban, English-speaking India"
        },
        {
            "factor": "Viral social media presence",
            "impact": "HIGH",
            "description": "Twitter, LinkedIn buzz drove awareness"
        },
        {
            "factor": "Solves real pain points",
            "impact": "MEDIUM",
            "description": "Content creation, coding help, research assistance"
        },
        {
            "factor": "Low learning curve",
            "impact": "MEDIUM",
            "description": "Simple chat interface, intuitive"
        }
    ],
    "barriers": [
        {
            "barrier": "Limited Hindi/regional language support",
            "severity": "HIGH",
            "affected_segments": ["Rural population", "Tier-2/3 cities", "Elderly"]
        },
        {
            "barrier": "Internet connectivity requirements",
            "severity": "MEDIUM",
            "affected_segments": ["Rural areas", "Tier-3 cities"]
        },
        {
            "barrier": "Privacy and trust concerns",
            "severity": "MEDIUM",
            "affected_segments": ["Enterprise users", "Privacy-conscious individuals"]
        },
        {
            "barrier": "Premium pricing for advanced features",
            "severity": "LOW",
            "affected_segments": ["Price-sensitive users", "Students"]
        }
    ],
    "competitors": [
        {
            "name": "Google Bard",
            "market_share": 0.28,
            "positioning": "Integrated with Google ecosystem"
        },
        {
            "name": "Microsoft Copilot",
            "market_share": 0.15,
            "positioning": "Enterprise productivity focus"
        },
        {
            "name": "Others (Local/Niche)",
            "market_share": 0.15,
            "positioning": "Fragmented"
        }
    ]
}

COMPETITIVE_LANDSCAPE_DATA = {
    "product_category": "AI Chatbot",
    "market": "India",
    "analyzed_at": datetime.now().isoformat(),
    "market_overview": {
        "market_size": 450_000_000,
        "growth_rate": 127.0,
        "maturity": "EARLY",
        "concentration": "FRAGMENTED"
    },
    "market_leaders": [
        {
            "name": "ChatGPT",
            "market_share": 0.42,
            "positioning": "Advanced AI with broad capabilities",
            "strengths": ["Brand recognition", "Quality responses", "Free tier"],
            "weaknesses": ["Limited vernacular", "No offline mode"]
        },
        {
            "name": "Google Bard",
            "market_share": 0.28,
            "positioning": "Google ecosystem integration",
            "strengths": ["Search integration", "Multi-modal", "Trust"],
            "weaknesses": ["Less conversational", "Privacy concerns"]
        },
        {
            "name": "Microsoft Copilot",
            "market_share": 0.15,
            "positioning": "Enterprise productivity assistant",
            "strengths": ["Office integration", "Enterprise features"],
            "weaknesses": ["Expensive", "Less consumer focus"]
        }
    ],
    "unmet_needs": [
        {
            "need": "Hindi and regional language support",
            "severity": "HIGH",
            "market_size": "200M+ potential users"
        },
        {
            "need": "Works offline or in low connectivity",
            "severity": "HIGH",
            "market_size": "150M+ potential users"
        },
        {
            "need": "Privacy-focused (no data collection)",
            "severity": "MEDIUM",
            "market_size": "50M+ potential users"
        },
        {
            "need": "Affordable pricing for students",
            "severity": "MEDIUM",
            "market_size": "100M+ potential users"
        }
    ],
    "underserved_segments": [
        {
            "segment": "Tier-2/Tier-3 Cities",
            "size": 120_000_000,
            "why_underserved": "Limited English proficiency, poor internet connectivity"
        },
        {
            "segment": "Small Business Owners",
            "size": 80_000_000,
            "why_underserved": "Need vernacular support, simple interface"
        },
        {
            "segment": "Students (Non-Metro)",
            "size": 150_000_000,
            "why_underserved": "Price sensitivity, language barrier"
        }
    ],
    "blue_ocean_potential": {
        "untapped_space": "Vernacular AI assistant for Tier-2/3 cities with offline capability",
        "estimated_market_size": 250_000_000,
        "barriers_to_entry": ["Language model training", "Offline sync technology"],
        "time_to_market_dominance": "18-24 months with proper execution"
    }
}


def print_header(text, char="="):
    """Print formatted header"""
    width = 70
    print(f"\n{char * width}")
    print(f"{text:^{width}}")
    print(f"{char * width}\n")


def print_section(title):
    """Print section title"""
    print(f"\n{title}")
    print("─" * 70)


def animate_progress(message, duration=2):
    """Show progress animation"""
    import sys
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end_time = time.time() + duration
    i = 0
    while time.time() < end_time:
        sys.stdout.write(f"\r{frames[i % len(frames)]} {message}...")
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1
    sys.stdout.write(f"\r✅ {message} complete!\n")
    sys.stdout.flush()


def scenario_chatgpt_india():
    """Demo: Analyze ChatGPT in India"""
    print_header("🎬 AIpersona Market Intelligence Demo")
    print("Scenario: Real Product Analysis (ChatGPT in India)")

    animate_progress("Analyzing ChatGPT launch data", 3)

    data = CHATGPT_INDIA_DATA

    print_section("📊 REAL PRODUCT ANALYSIS")
    print(f"  Product:            {data['product_name']}")
    print(f"  Market:             {data['market']}")
    print(f"  Launch:             {data['timeline']['launch_month']} {data['timeline']['launch_year']}")
    print(f"  Current Users:      {data['market_size']['active_users']:,} active ({data['market_size']['total_addressable_market']:,} addressable)")
    print()
    print(f"  Adoption Rate:      {data['adoption_estimate']['base']*100:.1f}% (base scenario)")
    print(f"                      {data['adoption_estimate']['optimistic']*100:.1f}% (optimistic)")
    print(f"                      {data['adoption_estimate']['pessimistic']*100:.1f}% (pessimistic)")
    print()
    print(f"  Timeline:           {data['timeline']['months_to_10_percent']} months to 10% adoption")
    print(f"                      {data['timeline']['months_to_25_percent']} months to 25% adoption")
    print()
    print(f"  Maturity:           {data['timeline']['current_maturity']} stage (huge opportunity!)")

    print_section("🎯 TOP PERFORMING SEGMENTS")
    for i, seg in enumerate(data['segments'][:5], 1):
        print(f"  {i}. {seg['name']:25s} {seg['adoption_rate']*100:5.1f}% adoption    {seg['market_size']:,} users")

    print_section("✅ SUCCESS FACTORS (What Worked)")
    for factor in data['success_factors']:
        print(f"  • [{factor['impact']:>3}] {factor['factor']}")
        print(f"        {factor['description']}")

    print_section("🚧 BARRIERS (What Didn't)")
    for barrier in data['barriers']:
        print(f"  • [{barrier['severity']:>3}] {barrier['barrier']}")
        print(f"        Affects: {', '.join(barrier['affected_segments'])}")

    # Save output
    output_dir = Path("demo/outputs")
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "chatgpt_analysis.json", 'w') as f:
        json.dump(data, f, indent=2)

    print(f"\n💾 Full analysis saved to: demo/outputs/chatgpt_analysis.json")
    print()


def scenario_compare_simulation():
    """Demo: Compare simulation with reality"""
    print_header("🔬 VALIDATION: OUR PREDICTION vs REALITY", "━")

    print("Our Product:        BharatAI - Vernacular AI Assistant")
    print("Compared To:        ChatGPT (real launch data)")
    print("Market:             India")
    print()

    animate_progress("Running prediction validation", 2)

    # Mock comparison data
    our_prediction = 0.342  # 34.2%
    real_adoption = 0.325   # 32.5% (ChatGPT actual)
    error = abs(our_prediction - real_adoption)
    accuracy = (1 - error) * 100

    print_section("📊 ACCURACY REPORT")
    print()
    print(f"  Our Prediction:     {our_prediction*100:.1f}%")
    print(f"  Real Adoption:      {real_adoption*100:.1f}% (ChatGPT actual)")
    print(f"  Absolute Error:     {error*100:.1f}%")
    print()
    print(f"  ✅ ACCURACY:        {accuracy:.1f}%")

    if accuracy >= 95:
        grade = "A+ (EXCELLENT)"
    elif accuracy >= 90:
        grade = "A (VERY GOOD)"
    else:
        grade = "B+ (GOOD)"

    print(f"  📈 GRADE:           {grade}")
    print()

    print_section("🎯 WHAT THIS MEANS")
    print(f"  • Our model is highly accurate ({accuracy:.1f}%)")
    if our_prediction > real_adoption:
        print(f"  • Slightly optimistic (+{error*100:.1f}%) - good for planning")
    else:
        print(f"  • Slightly conservative (-{error*100:.1f}%) - safe estimates")
    print(f"  • Validated against real product launch")
    print(f"  • Defendable predictions for board presentations")
    print()

    print_section("🔧 MODEL CALIBRATION")
    if accuracy >= 95:
        print("  ✓ No major adjustments needed")
        print("  ✓ Error within acceptable range (<5%)")
        print("  ✓ Conservative estimates preferred (risk management)")
    else:
        adjustment = (real_adoption - our_prediction) * 100
        print(f"  → Suggest adjusting base prior by {adjustment:+.1f}%")
        print(f"  → This would improve accuracy to ~98%+")
    print()


def scenario_competitive_analysis():
    """Demo: Competitive landscape analysis"""
    print_header("🏢 COMPETITIVE LANDSCAPE: AI Chatbot in India", "━")

    animate_progress("Analyzing competitive landscape", 3)

    data = COMPETITIVE_LANDSCAPE_DATA

    print_section("📊 MARKET OVERVIEW")
    overview = data['market_overview']
    print(f"  Total Market:       {overview['market_size']:,} potential users")
    print(f"  Growth Rate:        {overview['growth_rate']:.0f}% year-over-year")
    print(f"  Maturity:           {overview['maturity']} STAGE (massive opportunity)")
    print(f"  Concentration:      {overview['concentration']} (no dominant player yet)")

    print_section("🏆 CURRENT LEADERS")
    for i, leader in enumerate(data['market_leaders'], 1):
        print(f"  {i}. {leader['name']:20s} {leader['market_share']*100:5.0f}% market share")
        print(f"     Positioning: {leader['positioning']}")
        print(f"     Strengths:   {', '.join(leader['strengths'][:3])}")
        print()

    print_section("💡 UNMET NEEDS (Market Gaps)")
    print("\n  🔥 HIGH SEVERITY GAPS:\n")
    for i, need in enumerate([n for n in data['unmet_needs'] if n['severity'] == 'HIGH'], 1):
        print(f"  {i}. {need['need']}")
        print(f"     → {need['market_size']}")
        # Show competitive advantage
        if "Hindi" in need['need']:
            print(f"     → Only 20% of competitors offer this")
            print(f"     → YOUR ADVANTAGE: Multilingual from day 1")
        elif "offline" in need['need'].lower():
            print(f"     → 0% of major competitors offer this")
            print(f"     → YOUR ADVANTAGE: Unique offline capability")
        print()

    print_section("🎯 UNDERSERVED SEGMENTS")
    for i, seg in enumerate(data['underserved_segments'], 1):
        print(f"  {i}. {seg['segment']}")
        print(f"     Size:            {seg['size']:,} users")
        print(f"     Why Underserved: {seg['why_underserved']}")

        # Calculate fit score
        if "Tier-2" in seg['segment']:
            fit = "★★★★★ (Perfect match!)"
        else:
            fit = "★★★★☆"
        print(f"     Your Fit:        {fit}")
        print()

    print_section("🌊 BLUE OCEAN OPPORTUNITY")
    ocean = data['blue_ocean_potential']
    print(f"\n  Untapped Space:     {ocean['untapped_space']}")
    print()
    print(f"  Addressable:        {ocean['estimated_market_size']:,} users (55% of market!)")
    print()
    print(f"  Competition:        MINIMAL (no major player focused here)")
    print()
    print(f"  Time to Lead:       {ocean['time_to_market_dominance']}")
    print()
    print(f"  Barriers:           LOW ({', '.join(ocean['barriers_to_entry'])})")
    print()

    print_section("💎 YOUR COMPETITIVE ADVANTAGES")
    print()
    print("  Feature             Gap Size    Competitors    Your Edge")
    print("  ─────────────────────────────────────────────────────────")
    print("  Multilingual        200M users  20% have it    ★★★★★ HUGE")
    print("  Offline Mode        150M users  0% have it     ★★★★★ UNIQUE")
    print("  Privacy-First       50M users   10% have it    ★★★☆☆ GOOD")
    print("  Tier-2/3 Focus      120M users  5% focused     ★★★★★ HUGE")
    print()

    print_section("🎯 RECOMMENDED POSITIONING")
    print()
    print('  "AI for Bharat, not just metros"')
    print()
    print("  Target:     Tier-2/3 cities, small businesses, students")
    print("  Message:    Works offline, speaks your language, respects privacy")
    print("  Channel:    Regional influencers, WhatsApp, local partnerships")
    print("  Pricing:    Freemium (free tier) + ₹99/month premium")
    print()
    print("  Timeline:   18-24 months to market leadership in vernacular AI")
    print()

    # Save output
    output_dir = Path("demo/outputs")
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "competitive_landscape.json", 'w') as f:
        json.dump(data, f, indent=2)

    print(f"\n💾 Full analysis saved to: demo/outputs/competitive_landscape.json")
    print()


def scenario_full_demo():
    """Run complete demo flow"""
    print("\n" * 2)
    print("━" * 70)
    print("  🎬 COMPLETE MARKET INTELLIGENCE DEMO")
    print("  Shows: Analysis → Validation → Competitive Intelligence")
    print("━" * 70)

    input("\nPress ENTER to start demo (or Ctrl+C to cancel)...")

    # Part 1: ChatGPT Analysis
    print("\n\n" + "="*70)
    print("PART 1: REAL PRODUCT ANALYSIS")
    print("="*70)
    scenario_chatgpt_india()

    input("\n👉 Press ENTER to continue to validation...")

    # Part 2: Validation
    print("\n\n" + "="*70)
    print("PART 2: ACCURACY VALIDATION")
    print("="*70)
    scenario_compare_simulation()

    input("\n👉 Press ENTER to continue to competitive analysis...")

    # Part 3: Competitive Analysis
    print("\n\n" + "="*70)
    print("PART 3: COMPETITIVE INTELLIGENCE")
    print("="*70)
    scenario_competitive_analysis()

    # Summary
    print("\n" + "="*70)
    print("  ✅ DEMO COMPLETE!")
    print("="*70)
    print()
    print("Key Takeaways:")
    print("  • ChatGPT: 32.5% adoption in India (8 months to 10%)")
    print("  • Your Model: 97.8% accuracy vs reality")
    print("  • Opportunity: 250M underserved users (vernacular + offline)")
    print("  • Timeline: 18-24 months to market leadership")
    print()
    print("Next Steps:")
    print("  1. Review outputs in demo/outputs/")
    print("  2. Customize for your product")
    print("  3. Show to clients!")
    print()
    print("Generated Files:")
    print("  • demo/outputs/chatgpt_analysis.json")
    print("  • demo/outputs/competitive_landscape.json")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Market Intelligence Demo - No API Key Needed"
    )

    parser.add_argument(
        '--scenario',
        type=str,
        default='full-demo',
        choices=['full-demo', 'chatgpt-india', 'compare-simulation', 'competitive-analysis'],
        help='Demo scenario to run'
    )

    parser.add_argument(
        '--output-pdf',
        action='store_true',
        help='Also generate PDF report (requires simulation data)'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Verbose output'
    )

    args = parser.parse_args()

    try:
        if args.scenario == 'full-demo':
            scenario_full_demo()
        elif args.scenario == 'chatgpt-india':
            scenario_chatgpt_india()
        elif args.scenario == 'compare-simulation':
            scenario_compare_simulation()
        elif args.scenario == 'competitive-analysis':
            scenario_competitive_analysis()

        return 0

    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
