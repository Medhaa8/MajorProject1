"""
Synthetic Dataset Generator for Fake Job Offers
Generates 200+ training samples combining fake and real job offers
"""

import csv
import random
from datetime import datetime, timedelta
from typing import List, Dict

# Fake offer templates
FAKE_OFFER_TEMPLATES = [
    "Congratulations! You have been selected for {company} internship. Click here: {link} to confirm within 24 hours. Pay processing fee of ₹2999 to confirm your position.",
    "URGENT: {company} needs immediate {position} in your area. Work from home, earn ₹50k/month. Send ₹500 for documents. Contact: {email}",
    "Dear candidate, You are chosen for {company} {position}. Verify your bank details here: {link} to complete registration. Limited time offer!",
    "WOW! Easy money - ₹10k/month for just 2 hours work daily. No experience needed. WhatsApp us: {contact}",
    "EXCLUSIVE: {company} is hiring {position}s urgently. Confirm your participation by sending your details to {email}. Payment required: ₹1999",
    "Congratulations! You won internship at {company}. Claim your offer by clicking {link} NOW. Act urgently!",
    "Hey! {company} has a secret job offer for you. High salary, work from anywhere. Reply with your password for verification.",
    "{company} requires your OTP for verification. Send OTP received on your phone to {email} immediately.",
    "Urgent hiring for {position} role. Salary: ₹{salary}. No experience needed! Work from home. Limited positions left. Pay ₹{fee} now!",
    "Dear {name}, Your LinkedIn profile matches our {position} requirement at {company}. Click to accept: {link}. Processing fee: ₹2500",
]

# Real offer templates
REAL_OFFER_TEMPLATES = [
    "Dear {name}, We are pleased to inform you that you have been selected for our {position} internship program starting {date}. You will work with our {team} team at our {location} office. Please confirm your acceptance by replying to this email.",
    "Congratulations on your selection for the {position} role at {company}. Your package details will be shared in a separate email. Regards, {hr_name} - HR Department",
    "We are happy to extend an offer for the {position} position. Your responsibilities will include {responsibilities}. Please review the attached offer letter.",
    "Dear Candidate, Thank you for your interest in {company}. We would like to invite you for {position} internship. Please find the detailed offer in the attachment.",
    "Offer Letter: {company} offers you {position} role with {duration}. Joining date: {date}. Compensation and benefits details attached.",
    "Welcome to {company}! Your {position} internship offer has been approved. Please complete your background check by {deadline}.",
    "Dear {name}, We are glad to welcome you as {position} at {company}. Your offer letter with all details is attached. Report by {date}.",
    "Congratulations! {company} is thrilled to have you as {position}. Detailed terms and conditions are in the attached document.",
    "Thank you for your interest. {company} is pleased to offer you the {position} position effective {date}. Please sign and return the offer letter.",
    "Dear Applicant, Your application for {position} has been successful. Your official offer letter is attached. Welcome aboard!",
]

# Components
COMPANIES = ["Google", "Amazon", "Microsoft", "Apple", "TCS", "Infosys", "Cognizant", 
             "Accenture", "Deloitte", "IBM", "Goldman Sachs", "JPMorgan", "Facebook Meta",
             "Netflix", "Uber", "Airbnb", "Samsung", "Intel", "Nvidia", "Tesla"]

POSITIONS = ["Software Engineer", "Data Analyst", "Product Manager", "Business Analyst",
             "Full Stack Developer", "ML Engineer", "DevOps Engineer", "UX Designer",
             "Sales Executive", "Financial Analyst", "Operations Manager", "HR Associate"]

TEAMS = ["Engineering", "Product", "Data Science", "Sales", "Marketing", "Operations",
         "Finance", "HR", "Quality Assurance", "Customer Success"]

LOCATIONS = ["Bangalore", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune",
             "San Francisco", "New York", "London", "Singapore", "Dublin"]

FREE_EMAILS = ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com"]
COMPANY_EMAILS = ["google.com", "amazon.com", "microsoft.com", "ibm.com", 
                  "apple.com", "tcs.co.in", "infosys.com", "accenture.com"]

# Suspicious elements
SUSPICIOUS_LINKS = ["bit.ly/xyz123", "tinyurl.com/abc", "short.link/job", "ow.ly/secure"]
URGENCY_PHRASES = ["URGENT", "LIMITED TIME", "ACT NOW", "24 HOURS ONLY", "HURRY"]
PAYMENT_AMOUNTS = ["999", "1999", "2999", "4999", "5000", "500"]


def generate_fake_offers(count: int = 100) -> List[Dict]:
    """Generate fake job offer samples"""
    samples = []
    
    for i in range(count):
        template = random.choice(FAKE_OFFER_TEMPLATES)
        company = random.choice(COMPANIES)
        position = random.choice(POSITIONS)
        email = random.choice(["admin@" + company.lower().replace(" ", "") + ".com",
                              f"hr{random.randint(1,9)}@gmail.com",
                              f"noreply@{random.choice(FREE_EMAILS)}"])
        link = random.choice(SUSPICIOUS_LINKS)
        contact = f"+91-{random.randint(7000000000, 9999999999)}"
        name = random.choice(["Rahul", "Priya", "Amit", "Neha", "Arjun"])
        salary = random.randint(10000, 50000)
        fee = random.choice(PAYMENT_AMOUNTS)
        
        text = template.format(
            company=company, position=position, email=email,
            link=link, contact=contact, name=name, salary=salary, fee=fee
        )
        
        samples.append({
            'text': text,
            'label': 'Fake',
            'is_fake': 1,
            'has_payment_request': 1 if 'payment' in text.lower() or '₹' in text else 0,
            'has_urgency': 1 if any(phrase.lower() in text.lower() for phrase in URGENCY_PHRASES) else 0,
            'has_url_shortener': 1 if any(link in text for link in SUSPICIOUS_LINKS) else 0,
            'has_free_email': 1 if any(fe in email for fe in FREE_EMAILS) else 0,
        })
    
    return samples


def generate_real_offers(count: int = 100) -> List[Dict]:
    """Generate real job offer samples"""
    samples = []
    
    for i in range(count):
        template = random.choice(REAL_OFFER_TEMPLATES)
        company = random.choice(COMPANIES)
        position = random.choice(POSITIONS)
        team = random.choice(TEAMS)
        location = random.choice(LOCATIONS)
        email = f"hr@{company.lower().replace(' ', '')}.com"
        hr_name = random.choice(["John Smith", "Sarah Johnson", "Priya Sharma", "Amit Kumar"])
        date = (datetime.now() + timedelta(days=random.randint(7, 30))).strftime("%B %d, %Y")
        deadline = (datetime.now() + timedelta(days=random.randint(14, 45))).strftime("%B %d, %Y")
        responsibilities = "development, testing, documentation"
        duration = random.choice(["3 months", "6 months", "12 months full-time"])
        name = random.choice(["Rahul", "Priya", "Amit", "Neha", "Arjun"])
        
        text = template.format(
            name=name, company=company, position=position, team=team,
            location=location, email=email, hr_name=hr_name, date=date,
            deadline=deadline, responsibilities=responsibilities, duration=duration
        )
        
        samples.append({
            'text': text,
            'label': 'Real',
            'is_fake': 0,
            'has_payment_request': 0,
            'has_urgency': 0,
            'has_url_shortener': 0,
            'has_free_email': 0,
        })
    
    return samples


def create_dataset_csv(output_path: str = 'dataset/fake_offers_dataset.csv', 
                       fake_count: int = 120, real_count: int = 120):
    """
    Create and save CSV dataset
    """
    import os
    
    # Create directory if it doesn't exist
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    print(f"Generating {fake_count} fake offers...")
    fake_samples = generate_fake_offers(fake_count)
    
    print(f"Generating {real_count} real offers...")
    real_samples = generate_real_offers(real_count)
    
    # Combine and shuffle
    all_samples = fake_samples + real_samples
    random.shuffle(all_samples)
    
    # Save to CSV
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['text', 'label', 'is_fake', 'has_payment_request', 
                     'has_urgency', 'has_url_shortener', 'has_free_email']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_samples)
    
    print(f"✓ Dataset created: {output_path}")
    print(f"  Total samples: {len(all_samples)}")
    print(f"  Fake samples: {fake_count}")
    print(f"  Real samples: {real_count}")


if __name__ == '__main__':
    # Use absolute path based on script location
    import os
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_file = os.path.join(script_dir, 'fake_offers_dataset.csv')
    create_dataset_csv(output_file)
