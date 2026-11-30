"""Build complete, hand-curated evaluation datasets: 20 contracts, 100 test messages, 20 effort tasks."""
from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

CONTRACTS_20 = [
    {
        "contract_text": "Statement of Work: Build a 5-page marketing website in Webflow (Home, About, Services, Pricing, Contact). Includes 2 rounds of design revisions. Backend APIs, user authentication, and copywriting are excluded. Delivery deadline: Dec 20, 2026. Fixed price: $1,200.",
        "gold_ledger": {"deliverables": ["5-page marketing website in Webflow"], "exclusions": ["Backend APIs", "user authentication", "copywriting"], "revision_rounds": 2, "deadline": "Dec 20, 2026", "price": "$1,200"},
    },
    {
        "contract_text": "Brand Identity Brief: Deliver 1 primary logo, 2 secondary marks, color palette, and typography guide. Up to 3 revision rounds included. Print packaging design and pitch deck slides are not included. Due: Jan 15, 2027. Total fee: $600.",
        "gold_ledger": {"deliverables": ["1 primary logo", "2 secondary marks", "color palette", "typography guide"], "exclusions": ["Print packaging design", "pitch deck slides"], "revision_rounds": 3, "deadline": "Jan 15, 2027", "price": "$600"},
    },
    {
        "contract_text": "Shopify Storefront Agreement: Set up Dawn theme, upload up to 25 products, configure Stripe and Cash on Delivery, and connect custom domain. Includes 2 revision rounds. Custom Liquid app development and product photography are excluded. Launch date: Feb 1, 2027. Price: $950.",
        "gold_ledger": {"deliverables": ["Set up Dawn theme", "upload up to 25 products", "configure Stripe and Cash on Delivery", "connect custom domain"], "exclusions": ["Custom Liquid app development", "product photography"], "revision_rounds": 2, "deadline": "Feb 1, 2027", "price": "$950"},
    },
    {
        "contract_text": "React SaaS MVP Scope: Build user dashboard, CSV export, and role-based admin table in React + FastAPI. 1 round of UI polish revisions included. Mobile native app, SSO/SAML, and cloud DevOps setup are excluded. Deadline: Mar 10, 2027. Fee: $3,500.",
        "gold_ledger": {"deliverables": ["user dashboard", "CSV export", "role-based admin table"], "exclusions": ["Mobile native app", "SSO/SAML", "cloud DevOps setup"], "revision_rounds": 1, "deadline": "Mar 10, 2027", "price": "$3,500"},
    },
    {
        "contract_text": "SEO Content Retainer: Write 4 long-form blog posts (1,500 words each) with keyword research and meta descriptions per month. Includes 2 rounds of edits per article. Backlink outreach, technical site speed fixes, and social media graphics are excluded. Delivery: last Friday of each month. Monthly fee: $800.",
        "gold_ledger": {"deliverables": ["4 long-form blog posts (1,500 words each)", "keyword research", "meta descriptions"], "exclusions": ["Backlink outreach", "technical site speed fixes", "social media graphics"], "revision_rounds": 2, "deadline": "last Friday of each month", "price": "$800"},
    },
    {
        "contract_text": "Mobile UI/UX Design Brief: Design 12 iOS app screens in Figma with interactive prototype and component library. 2 rounds of design revisions included. Android adaptations, frontend coding, and custom 3D illustrations are out of scope. Deadline: Jan 28, 2027. Fixed fee: $1,800.",
        "gold_ledger": {"deliverables": ["12 iOS app screens in Figma", "interactive prototype", "component library"], "exclusions": ["Android adaptations", "frontend coding", "custom 3D illustrations"], "revision_rounds": 2, "deadline": "Jan 28, 2027", "price": "$1,800"},
    },
    {
        "contract_text": "YouTube Video Editing Package: Edit 4 talking-head videos (up to 15 minutes each) with color grading, captions, and stock music. Includes 2 revision rounds per video. Custom thumbnail design, Shorts cutdowns, and scriptwriting are excluded. Turnaround: 5 days per video. Total price: $500.",
        "gold_ledger": {"deliverables": ["Edit 4 talking-head videos", "color grading", "captions", "stock music"], "exclusions": ["Custom thumbnail design", "Shorts cutdowns", "scriptwriting"], "revision_rounds": 2, "deadline": "5 days per video", "price": "$500"},
    },
    {
        "contract_text": "WordPress Speed & Security Audit: Optimize Core Web Vitals, configure caching plugin, update WordPress core/plugins, and enable daily backups. 1 follow-up check included. Theme redesign, WooCommerce custom checkout, and content migration are excluded. Deadline: Dec 12, 2026. Price: $450.",
        "gold_ledger": {"deliverables": ["Optimize Core Web Vitals", "configure caching plugin", "update WordPress core/plugins", "enable daily backups"], "exclusions": ["Theme redesign", "WooCommerce custom checkout", "content migration"], "revision_rounds": 1, "deadline": "Dec 12, 2026", "price": "$450"},
    },
    {
        "contract_text": "Power BI Sales Dashboard SOW: Connect to PostgreSQL sales database, build 3 executive report pages (Revenue, Churn, Regional Performance), and write refresh documentation. Includes 2 revision rounds. Data warehouse ETL pipelines and CRM integration are excluded. Delivery: Feb 14, 2027. Fixed price: $1,400.",
        "gold_ledger": {"deliverables": ["Connect to PostgreSQL sales database", "3 executive report pages", "refresh documentation"], "exclusions": ["Data warehouse ETL pipelines", "CRM integration"], "revision_rounds": 2, "deadline": "Feb 14, 2027", "price": "$1,400"},
    },
    {
        "contract_text": "Landing Page Copywriting Brief: Write conversion copy for 1 SaaS homepage and 3 onboarding emails. Up to 2 rounds of copy revisions included. Visual design, A/B test implementation, and case study interviews are excluded. Due: Dec 18, 2026. Fee: $700.",
        "gold_ledger": {"deliverables": ["conversion copy for 1 SaaS homepage", "3 onboarding emails"], "exclusions": ["Visual design", "A/B test implementation", "case study interviews"], "revision_rounds": 2, "deadline": "Dec 18, 2026", "price": "$700"},
    },
    {
        "contract_text": "Python Web Scraper Contract: Build a Scrapy spider for 2 public job boards exporting daily CSV files with basic error logging. Includes 1 round of bug-fix revisions. Proxy hosting costs, CAPTCHA solving, and web dashboard UI are excluded. Deadline: Jan 10, 2027. Price: $650.",
        "gold_ledger": {"deliverables": ["Scrapy spider for 2 public job boards", "daily CSV export", "basic error logging"], "exclusions": ["Proxy hosting costs", "CAPTCHA solving", "web dashboard UI"], "revision_rounds": 1, "deadline": "Jan 10, 2027", "price": "$650"},
    },
    {
        "contract_text": "Social Media Design Pack: Create 15 editable Canva templates for Instagram and LinkedIn aligned with existing brand colors. Includes 2 revision rounds. Copywriting, post scheduling, and animated Reels are excluded. Delivery: Jan 5, 2027. Fixed fee: $350.",
        "gold_ledger": {"deliverables": ["15 editable Canva templates for Instagram and LinkedIn"], "exclusions": ["Copywriting", "post scheduling", "animated Reels"], "revision_rounds": 2, "deadline": "Jan 5, 2027", "price": "$350"},
    },
    {
        "contract_text": "Next.js Blog Migration: Migrate 40 Markdown posts from Ghost to Next.js MDX, preserve existing URL slugs, and deploy to Vercel. Includes 1 round of QA fixes. Custom CMS admin panel, newsletter signup automation, and comment system are excluded. Due: Feb 20, 2027. Price: $1,100.",
        "gold_ledger": {"deliverables": ["Migrate 40 Markdown posts to Next.js MDX", "preserve existing URL slugs", "deploy to Vercel"], "exclusions": ["Custom CMS admin panel", "newsletter signup automation", "comment system"], "revision_rounds": 1, "deadline": "Feb 20, 2027", "price": "$1,100"},
    },
    {
        "contract_text": "Pitch Deck Design SOW: Redesign an existing 15-slide Series A pitch deck in Google Slides with custom charts and icons. Up to 3 revision rounds included. Financial modeling, market research, and copywriting from scratch are excluded. Deadline: Dec 22, 2026. Fee: $900.",
        "gold_ledger": {"deliverables": ["Redesign 15-slide Series A pitch deck in Google Slides", "custom charts and icons"], "exclusions": ["Financial modeling", "market research", "copywriting from scratch"], "revision_rounds": 3, "deadline": "Dec 22, 2026", "price": "$900"},
    },
    {
        "contract_text": "Google Ads Setup Package: Audit existing account, build 2 Search campaigns with 6 ad groups, and configure GA4 conversion tracking. 1 round of keyword revisions included. Ad spend budget, landing page design, and Meta/TikTok ads are excluded. Launch: Jan 12, 2027. Fixed fee: $550.",
        "gold_ledger": {"deliverables": ["Audit existing account", "2 Search campaigns with 6 ad groups", "GA4 conversion tracking"], "exclusions": ["Ad spend budget", "landing page design", "Meta/TikTok ads"], "revision_rounds": 1, "deadline": "Jan 12, 2027", "price": "$550"},
    },
    {
        "contract_text": "RAG Chatbot Prototype: Build a FastAPI + pgvector Q&A prototype over 50 PDF policy documents with a simple Streamlit UI. Includes 2 feedback iterations. Production Kubernetes deployment, user login, and Slack bot integration are excluded. Deadline: Mar 1, 2027. Price: $2,200.",
        "gold_ledger": {"deliverables": ["FastAPI + pgvector Q&A prototype over 50 PDF policy documents", "simple Streamlit UI"], "exclusions": ["Production Kubernetes deployment", "user login", "Slack bot integration"], "revision_rounds": 2, "deadline": "Mar 1, 2027", "price": "$2,200"},
    },
    {
        "contract_text": "Email Marketing Flows (Klaviyo): Set up 3 automated flows (Welcome, Abandoned Cart, Post-Purchase) with 3 emails each using client-provided photos. 2 rounds of revisions included. Custom HTML coding outside Klaviyo, SMS campaigns, and list cleaning are excluded. Due: Jan 25, 2027. Fee: $750.",
        "gold_ledger": {"deliverables": ["3 automated Klaviyo flows (Welcome, Abandoned Cart, Post-Purchase)"], "exclusions": ["Custom HTML coding outside Klaviyo", "SMS campaigns", "list cleaning"], "revision_rounds": 2, "deadline": "Jan 25, 2027", "price": "$750"},
    },
    {
        "contract_text": "Flutter Bug-Fix Sprint: Resolve 8 documented checkout and push-notification bugs on iOS and Android, and submit builds to TestFlight/Play Console. Includes 1 round of regression fixes. New feature development and backend schema changes are excluded. Deadline: Dec 30, 2026. Fixed price: $1,300.",
        "gold_ledger": {"deliverables": ["Resolve 8 documented checkout and push-notification bugs", "submit builds to TestFlight/Play Console"], "exclusions": ["New feature development", "backend schema changes"], "revision_rounds": 1, "deadline": "Dec 30, 2026", "price": "$1,300"},
    },
    {
        "contract_text": "Technical Documentation SOW: Write OpenAPI 3.1 spec and developer quickstart guide for 12 REST endpoints. Includes 2 review rounds. SDK code generation, video tutorials, and API code refactoring are excluded. Delivery: Feb 5, 2027. Fee: $850.",
        "gold_ledger": {"deliverables": ["OpenAPI 3.1 spec for 12 REST endpoints", "developer quickstart guide"], "exclusions": ["SDK code generation", "video tutorials", "API code refactoring"], "revision_rounds": 2, "deadline": "Feb 5, 2027", "price": "$850"},
    },
    {
        "contract_text": "Podcast Audio Production: Edit, mix, and master 8 episodes (up to 45 minutes each) with intro/outro music and noise reduction. Includes 1 revision round per episode. Show notes writing, video podcast editing, and RSS hosting setup are excluded. Delivery: weekly on Mondays. Total price: $640.",
        "gold_ledger": {"deliverables": ["Edit, mix, and master 8 podcast episodes", "intro/outro music", "noise reduction"], "exclusions": ["Show notes writing", "video podcast editing", "RSS hosting setup"], "revision_rounds": 1, "deadline": "weekly on Mondays", "price": "$640"},
    },
]

# 10 contracts x 10 messages each = 100 hand-labelled test messages (34 in_scope, 33 ambiguous, 33 out_of_scope)
TEST_SUITES = [
    (
        "Acme Webflow Site",
        [
            {"clause_ref": "C1", "category": "deliverable", "text": "Build a 5-page marketing website in Webflow (Home, About, Services, Pricing, Contact)."},
            {"clause_ref": "C2", "category": "revision", "text": "Includes 2 rounds of design revisions and basic on-page SEO meta tags."},
            {"clause_ref": "C3", "category": "exclusion", "text": "Backend APIs, user authentication, e-commerce checkout, and copywriting are excluded."},
            {"clause_ref": "C4", "category": "deadline", "text": "Delivery deadline: Dec 20, 2026. Fixed price: $1,200."},
        ],
        [
            ("Can we swap the hero banner image on the Home page? This is our first revision round.", "in_scope"),
            ("Please add the meta title and description tags we sent for the Pricing page.", "in_scope"),
            ("In round 2 of revisions, can we change the Services section button color to navy?", "in_scope"),
            ("Can you check that the Contact form submits properly on mobile Safari?", "in_scope"),
            ("Could you also build a customer login portal where users download monthly PDF invoices?", "out_of_scope"),
            ("We decided to sell merch—please add a full Stripe shopping cart and checkout flow.", "out_of_scope"),
            ("Can you write all the marketing copy for the About and Services pages from scratch?", "out_of_scope"),
            ("Hey, could you also polish our sales pitch deck a bit before Friday?", "ambiguous"),
            ("Can we make the Pricing page a bit more interactive with some smart calculators?", "ambiguous"),
            ("While you're in Webflow, could you tweak a few things on our old blog site too?", "ambiguous"),
        ],
    ),
    (
        "Kora Coffee Brand Identity",
        [
            {"clause_ref": "C1", "category": "deliverable", "text": "Deliver 1 primary logo, 2 secondary marks, color palette, and typography guide."},
            {"clause_ref": "C2", "category": "revision", "text": "Up to 3 revision rounds included."},
            {"clause_ref": "C3", "category": "exclusion", "text": "Print packaging dielines, pitch deck slides, and social media templates are excluded."},
            {"clause_ref": "C4", "category": "price", "text": "Due: Jan 15, 2027. Total fee: $600."},
        ],
        [
            ("For revision 1, can we try a warmer terracotta shade in the color palette?", "in_scope"),
            ("Could you export the primary logo as SVG and transparent PNG?", "in_scope"),
            ("Can we adjust the letter spacing on the second secondary mark in round 2?", "in_scope"),
            ("Please design our 250g coffee bag print packaging dieline ready for the printer.", "out_of_scope"),
            ("Can you also create 15 Instagram launch post templates in Canva?", "out_of_scope"),
            ("We need a 12-slide investor pitch deck designed using the new brand.", "out_of_scope"),
            ("Can you also animate the logo into a 5-second intro for our café TV screens?", "out_of_scope"),
            ("Could you quickly mock up how the logo might look on a storefront sign?", "ambiguous"),
            ("Do you mind reviewing our printer's color proofs when they come back next week?", "ambiguous"),
            ("Could we explore one more completely different visual direction after round 3?", "ambiguous"),
        ],
    ),
    (
        "Nova Shopify Store",
        [
            {"clause_ref": "C1", "category": "deliverable", "text": "Set up Shopify Dawn theme, upload up to 25 products, configure Stripe and Cash on Delivery, and connect custom domain."},
            {"clause_ref": "C2", "category": "revision", "text": "Includes 2 revision rounds."},
            {"clause_ref": "C3", "category": "exclusion", "text": "Custom Liquid app development, ERP inventory sync, and product photography are excluded."},
            {"clause_ref": "C4", "category": "deadline", "text": "Launch date: Feb 1, 2027. Fixed price: $950."},
        ],
        [
            ("Here are the final 5 product CSV rows (bringing us to 22 products total) to upload.", "in_scope"),
            ("Can we verify Cash on Delivery shows up at checkout for Karachi addresses?", "in_scope"),
            ("For revision round 1, let's reorder the collection cards on the homepage.", "in_scope"),
            ("Please build a custom Shopify app in Liquid that calculates wholesale tiered discounts.", "out_of_scope"),
            ("We actually have 140 SKUs now—can you upload all 140 products before launch?", "out_of_scope"),
            ("Can you connect our SAP ERP system for real-time warehouse inventory sync?", "out_of_scope"),
            ("Could you shoot lifestyle photos of our top 10 jackets?", "out_of_scope"),
            ("Can you also set up a few automated abandoned-cart emails if it's quick?", "ambiguous"),
            ("Could you clean up the background on a couple of our product photos?", "ambiguous"),
            ("What would it take to make the store bilingual in English and Urdu?", "ambiguous"),
        ],
    ),
    (
        "Pulse React SaaS MVP",
        [
            {"clause_ref": "C1", "category": "deliverable", "text": "Build user dashboard, CSV export, and role-based admin table in React + FastAPI."},
            {"clause_ref": "C2", "category": "revision", "text": "1 round of UI polish revisions included."},
            {"clause_ref": "C3", "category": "exclusion", "text": "Mobile native app, SSO/SAML, and cloud DevOps setup are excluded."},
            {"clause_ref": "C4", "category": "price", "text": "Deadline: Mar 10, 2027. Fee: $3,500."},
        ],
        [
            ("Can the CSV export include the created_at column from the dashboard table?", "in_scope"),
            ("For our UI polish round, please align the filter dropdowns on the admin table.", "in_scope"),
            ("Can we restrict the Delete button in the admin table to users with the Admin role?", "in_scope"),
            ("An enterprise lead wants Okta SAML SSO—please add SSO/SAML authentication.", "out_of_scope"),
            ("Can you also package this as a native iOS and Android app?", "out_of_scope"),
            ("Please set up Terraform, AWS ECS, and CI/CD autoscaling for production.", "out_of_scope"),
            ("Could you add a full real-time Slack notification bot too?", "out_of_scope"),
            ("Can you add a couple of extra summary charts on the dashboard if they're easy?", "ambiguous"),
            ("Could you hop on a call with our client's IT team to explain the architecture?", "ambiguous"),
            ("Can we also export to PDF or Excel in addition to CSV?", "ambiguous"),
        ],
    ),
    (
        "Verge SEO Retainer",
        [
            {"clause_ref": "C1", "category": "deliverable", "text": "Write 4 long-form blog posts (1,500 words each) with keyword research and meta descriptions per month."},
            {"clause_ref": "C2", "category": "revision", "text": "Includes 2 rounds of edits per article."},
            {"clause_ref": "C3", "category": "exclusion", "text": "Backlink outreach, technical site speed fixes, and social media graphics are excluded."},
            {"clause_ref": "C4", "category": "price", "text": "Delivery: last Friday of each month. Monthly fee: $800."},
        ],
        [
            ("Attached are our round-1 tone edits for blog post #2.", "in_scope"),
            ("Could you share the target keyword list for this month's 4 posts?", "in_scope"),
            ("Please include a 155-character meta description for the fourth article.", "in_scope"),
            ("Can you run a cold email backlink outreach campaign to 50 SaaS blogs this month?", "out_of_scope"),
            ("Our Core Web Vitals dropped—please fix our WordPress JavaScript render blocking.", "out_of_scope"),
            ("Please design 8 custom LinkedIn carousel graphics to promote these posts.", "out_of_scope"),
            ("Can we bump the 4 articles up to 3,500 words each for the same monthly retainer?", "out_of_scope"),
            ("Could you also refresh one of our older 2024 blog posts while you're researching?", "ambiguous"),
            ("Can you upload and format the drafts directly inside our Webflow CMS?", "ambiguous"),
            ("Could you write a quick LinkedIn caption to go with each post?", "ambiguous"),
        ],
    ),
    (
        "FinFlow Mobile Figma UI",
        [
            {"clause_ref": "C1", "category": "deliverable", "text": "Design 12 iOS app screens in Figma with interactive prototype and component library."},
            {"clause_ref": "C2", "category": "revision", "text": "2 rounds of design revisions included."},
            {"clause_ref": "C3", "category": "exclusion", "text": "Android adaptations, frontend coding, and custom 3D illustrations are out of scope."},
            {"clause_ref": "C4", "category": "deadline", "text": "Deadline: Jan 28, 2027. Fixed fee: $1,800."},
        ],
        [
            ("In revision round 1, can we make the primary CTA button larger on the onboarding screens?", "in_scope"),
            ("Can you link the Settings icon to the Profile screen in the interactive Figma prototype?", "in_scope"),
            ("Please add the new status badge variants to the Figma component library.", "in_scope"),
            ("Can you also design all 12 screens adapted to Android Material 3 guidelines?", "out_of_scope"),
            ("Could you build the SwiftUI frontend code for these screens?", "out_of_scope"),
            ("We want 6 bespoke 3D Blender illustrations for the empty states.", "out_of_scope"),
            ("Can you add a dark mode version of all 12 screens plus 8 new admin screens?", "out_of_scope"),
            ("Could you tweak a couple of the icons so they feel more playful?", "ambiguous"),
            ("Can you join our sprint planning call next week to walk the devs through Figma?", "ambiguous"),
            ("Could we add 1 or 2 extra error-state screens just in case?", "ambiguous"),
        ],
    ),
    (
        "Apex YouTube Editing",
        [
            {"clause_ref": "C1", "category": "deliverable", "text": "Edit 4 talking-head videos (up to 15 minutes each) with color grading, captions, and stock music."},
            {"clause_ref": "C2", "category": "revision", "text": "Includes 2 revision rounds per video."},
            {"clause_ref": "C3", "category": "exclusion", "text": "Custom thumbnail design, Shorts cutdowns, and scriptwriting are excluded."},
            {"clause_ref": "C4", "category": "deadline", "text": "Turnaround: 5 days per video. Total price: $500."},
        ],
        [
            ("In edit round 1 for Video 2, please trim the 10-second pause at 04:12.", "in_scope"),
            ("Can we lower the background stock music volume slightly during the intro?", "in_scope"),
            ("There's a typo in the captions at 08:40—can you fix it in round 2?", "in_scope"),
            ("Can you also cut 5 vertical YouTube Shorts/Reels from each video?", "out_of_scope"),
            ("Please design 2 click-worthy custom YouTube thumbnails for Video 3.", "out_of_scope"),
            ("Can you write the full script for next week's episode?", "out_of_scope"),
            ("This week's raw footage is 55 minutes—can you edit it into a 45-minute documentary?", "out_of_scope"),
            ("Could you drop in a few extra B-roll clips if you have some handy?", "ambiguous"),
            ("Any chance you can deliver Video 4 in 24 hours instead of 5 days?", "ambiguous"),
            ("Could you also upload the final MP4 and write the YouTube timestamps?", "ambiguous"),
        ],
    ),
    (
        "MetricLab Power BI",
        [
            {"clause_ref": "C1", "category": "deliverable", "text": "Connect to PostgreSQL sales database, build 3 executive report pages (Revenue, Churn, Regional Performance), and write refresh documentation."},
            {"clause_ref": "C2", "category": "revision", "text": "Includes 2 revision rounds."},
            {"clause_ref": "C3", "category": "exclusion", "text": "Data warehouse ETL pipelines and CRM integration are excluded."},
            {"clause_ref": "C4", "category": "price", "text": "Delivery: Feb 14, 2027. Fixed price: $1,400."},
        ],
        [
            ("Can we filter the Regional Performance page by quarter in revision round 1?", "in_scope"),
            ("Please include the scheduled refresh steps in the handover documentation.", "in_scope"),
            ("Can we rename the 'Net MRR' label on the Revenue page to 'Monthly Recurring Revenue'?", "in_scope"),
            ("Please also build an Airflow ETL pipeline to pull HubSpot CRM deals into Postgres.", "out_of_scope"),
            ("We need 4 additional report pages for HR, Payroll, Marketing Attribution, and Inventory.", "out_of_scope"),
            ("Can you integrate Salesforce CRM API directly into our database?", "out_of_scope"),
            ("Could you run a 2-hour live Power BI training workshop for our 15 sales reps?", "ambiguous"),
            ("Can we add a quick forecast trendline to the Churn chart?", "ambiguous"),
            ("Could you check why one of our Postgres tables has duplicate order IDs?", "ambiguous"),
            ("Can we tweak the tooltip formatting on the Revenue KPI cards?", "in_scope"),
        ],
    ),
    (
        "DocuMind RAG Prototype",
        [
            {"clause_ref": "C1", "category": "deliverable", "text": "Build a FastAPI + pgvector Q&A prototype over 50 PDF policy documents with a simple Streamlit UI."},
            {"clause_ref": "C2", "category": "revision", "text": "Includes 2 feedback iterations."},
            {"clause_ref": "C3", "category": "exclusion", "text": "Production Kubernetes deployment, user login, and Slack bot integration are excluded."},
            {"clause_ref": "C4", "category": "price", "text": "Deadline: Mar 1, 2027. Price: $2,200."},
        ],
        [
            ("In feedback iteration 1, can the Streamlit UI display the source PDF filename under each answer?", "in_scope"),
            ("Here are 10 updated policy PDFs to replace the old versions in the 50-doc set.", "in_scope"),
            ("Can we adjust the chunk size in iteration 2 so policy tables don't split mid-row?", "in_scope"),
            ("Please deploy this on our AWS EKS Kubernetes cluster with autoscaling and Helm charts.", "out_of_scope"),
            ("We want employees to ask questions directly inside Slack—please build a Slack bot.", "out_of_scope"),
            ("Add Azure AD user login with per-department document permissions.", "out_of_scope"),
            ("Can you also fine-tune a custom Llama 70B model on our internal wiki?", "out_of_scope"),
            ("Could we test how it handles 200 scanned handwritten forms too?", "ambiguous"),
            ("Can you add a quick thumbs-up/thumbs-down feedback button in Streamlit?", "ambiguous"),
            ("Could you also write a short evaluation summary we can show our CTO?", "ambiguous"),
        ],
    ),
    (
        "ClearPath Copywriting",
        [
            {"clause_ref": "C1", "category": "deliverable", "text": "Write conversion copy for 1 SaaS homepage and 3 onboarding emails."},
            {"clause_ref": "C2", "category": "revision", "text": "Up to 2 rounds of copy revisions included."},
            {"clause_ref": "C3", "category": "exclusion", "text": "Visual design, A/B test implementation, and case study interviews are excluded."},
            {"clause_ref": "C4", "category": "deadline", "text": "Due: Dec 18, 2026. Fee: $700."},
        ],
        [
            ("For revision 1, can we make the homepage hero subheadline a bit more direct?", "in_scope"),
            ("Can onboarding email #3 highlight our 14-day free trial?", "in_scope"),
            ("In round 2, let's shorten the FAQ answers on the homepage by about 20%.", "in_scope"),
            ("Can you interview 3 of our customers and write full 1,000-word case studies?", "out_of_scope"),
            ("Please set up Optimizely A/B testing on our live website to test two headlines.", "out_of_scope"),
            ("Can you also design the Figma mockups for the new homepage?", "out_of_scope"),
            ("We also need copy for our Pricing, About, Security, and Careers pages.", "out_of_scope"),
            ("Could you suggest 2–3 alternative subject lines for each onboarding email?", "ambiguous"),
            ("Can you take a quick look at our Google Ads headlines to see if they match?", "ambiguous"),
            ("Could we add a short PS line to email #1 promoting our upcoming webinar?", "in_scope"),
        ],
    ),
]

TASKS_20 = [
    {"request": "Add Stripe checkout with webhook handling for subscription status.", "actual_hours": 6.0, "similar_tasks": [{"description": "Integrate Stripe one-time checkout and webhook", "actual_hours": 5.0}, {"description": "Add PayPal payment button", "actual_hours": 3.0}]},
    {"request": "Design 3 additional mobile app screens in Figma for onboarding.", "actual_hours": 4.5, "similar_tasks": [{"description": "Design 4 mobile screens in Figma", "actual_hours": 5.5}]},
    {"request": "Build user login with JWT authentication and password reset.", "actual_hours": 8.0, "similar_tasks": [{"description": "Build user login + JWT auth and client dashboard", "actual_hours": 10.0}]},
    {"request": "Create 12 editable Instagram launch templates in Canva.", "actual_hours": 5.0, "similar_tasks": [{"description": "Design 10 reusable Instagram carousel templates in Figma", "actual_hours": 4.5}]},
    {"request": "Design a print-ready 250g coffee bag packaging dieline.", "actual_hours": 4.0, "similar_tasks": [{"description": "Create print-ready coffee bag packaging dieline", "actual_hours": 3.5}]},
    {"request": "Polish a 15-slide investor pitch deck layout and charts.", "actual_hours": 3.5, "similar_tasks": [{"description": "Polish 15-slide investor pitch deck layout and charts", "actual_hours": 3.0}]},
    {"request": "Cut 5 vertical YouTube Shorts with captions from a 15-minute video.", "actual_hours": 3.0, "similar_tasks": [{"description": "Cut 4 vertical Reels with captions from long-form video", "actual_hours": 2.5}]},
    {"request": "Build a Slack bot that queries our FastAPI RAG endpoint.", "actual_hours": 6.5, "similar_tasks": [{"description": "Build Discord bot connected to FastAPI backend", "actual_hours": 6.0}]},
    {"request": "Add Okta SAML SSO login to a React + FastAPI app.", "actual_hours": 10.0, "similar_tasks": [{"description": "Implement Google OAuth + RBAC in FastAPI", "actual_hours": 7.0}]},
    {"request": "Write 2 customer case studies based on recorded interviews.", "actual_hours": 6.0, "similar_tasks": [{"description": "Write 1 long-form SaaS customer case study", "actual_hours": 3.0}]},
    {"request": "Upload 100 additional Shopify SKUs with variants and tags.", "actual_hours": 4.0, "similar_tasks": [{"description": "Upload 50 Shopify products via CSV and clean images", "actual_hours": 2.0}]},
    {"request": "Set up 3 automated Klaviyo email flows (Welcome, Cart, Winback).", "actual_hours": 7.5, "similar_tasks": [{"description": "Configure 2 Klaviyo email flows with templates", "actual_hours": 5.0}]},
    {"request": "Add dark mode variants to 12 existing iOS Figma screens.", "actual_hours": 5.5, "similar_tasks": [{"description": "Create dark mode token set for 10 Figma screens", "actual_hours": 4.5}]},
    {"request": "Build a Power BI Marketing Attribution report page.", "actual_hours": 5.0, "similar_tasks": [{"description": "Build Power BI Revenue & Churn dashboard page", "actual_hours": 4.5}]},
    {"request": "Configure AWS ECS + GitHub Actions CI/CD for FastAPI.", "actual_hours": 7.0, "similar_tasks": [{"description": "Dockerize FastAPI app and deploy to cloud VM with CI/CD", "actual_hours": 5.5}]},
    {"request": "Design 3 custom YouTube thumbnails in Photoshop/Figma.", "actual_hours": 2.0, "similar_tasks": [{"description": "Design 4 YouTube thumbnails", "actual_hours": 2.5}]},
    {"request": "Add PDF and Excel export alongside existing CSV export.", "actual_hours": 4.0, "similar_tasks": [{"description": "Build server-side PDF invoice generator in Python", "actual_hours": 3.5}]},
    {"request": "Translate a 5-page Webflow site into Urdu with RTL layout.", "actual_hours": 8.0, "similar_tasks": [{"description": "Localize 4-page marketing site with RTL CSS support", "actual_hours": 6.5}]},
    {"request": "Run a 50-prospect cold email backlink outreach campaign.", "actual_hours": 6.0, "similar_tasks": [{"description": "Build prospect list and run 40-lead outreach sequence", "actual_hours": 5.0}]},
    {"request": "Write OpenAPI docs and quickstart guide for 6 extra endpoints.", "actual_hours": 3.5, "similar_tasks": [{"description": "Document 10 REST endpoints in OpenAPI 3.1", "actual_hours": 5.5}]},
]


def main() -> None:
    contracts_path = DATA_DIR / "contracts_20.jsonl"
    with contracts_path.open("w", encoding="utf-8") as f:
        for row in CONTRACTS_20:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    messages_path = DATA_DIR / "messages_test_100.jsonl"
    counts = {"in_scope": 0, "ambiguous": 0, "out_of_scope": 0}
    with messages_path.open("w", encoding="utf-8") as f:
        for title, clauses, msgs in TEST_SUITES:
            for msg, label in msgs:
                counts[label] += 1
                f.write(
                    json.dumps(
                        {"contract_title": title, "clauses": clauses, "message": msg, "label": label},
                        ensure_ascii=False,
                    )
                    + "\n"
                )

    tasks_path = DATA_DIR / "tasks_20.jsonl"
    with tasks_path.open("w", encoding="utf-8") as f:
        for row in TASKS_20:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Wrote {len(CONTRACTS_20)} contracts -> {contracts_path}")
    print(f"Wrote {sum(counts.values())} test messages {counts} -> {messages_path}")
    print(f"Wrote {len(TASKS_20)} tasks -> {tasks_path}")


if __name__ == "__main__":
    main()
