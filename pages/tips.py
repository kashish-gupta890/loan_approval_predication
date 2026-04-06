# pages/tips.py

import streamlit as st

def show_tips():
    """Display comprehensive tips for loan approval"""
    
    st.markdown('<h2 class="sub-header">💡 Expert Tips to Improve Loan Approval Chances</h2>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    <div class="info-box">
        <h3>📌 Quick Summary</h3>
        <p>Follow these expert recommendations to significantly improve your chances of loan approval in India.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Credit Score Tips
    with st.expander("📊 Credit Score Improvement (Most Important)", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            **✅ Do's:**
            - Pay all EMIs and credit card bills on time
            - Keep credit utilization below 30%
            - Maintain a healthy credit mix
            - Check credit report regularly for errors
            - Keep old credit accounts active
            """)
        with col2:
            st.markdown("""
            **❌ Don'ts:**
            - Don't apply for multiple loans simultaneously
            - Avoid maxing out credit cards
            - Don't close old credit accounts
            - Avoid loan defaults at any cost
            - Don't ignore small dues
            """)
    
    # Income & Employment Tips
    with st.expander("💰 Income & Employment Optimization"):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            **✅ Do's:**
            - Show stable employment (2+ years preferred)
            - Include all income sources (rent, investments, freelance)
            - Provide latest ITR filings (3 years)
            - Maintain healthy bank statement with regular credits
            - Consider adding a co-applicant with good credit
            """)
        with col2:
            st.markdown("""
            **❌ Don'ts:**
            - Don't switch jobs before applying
            - Avoid inconsistent income patterns
            - Don't hide any income sources
            - Avoid large unexplained deposits
            - Don't apply during probation period
            """)
    
    # Debt Management Tips
    with st.expander("💳 Debt Management Strategies"):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            **✅ Do's:**
            - Keep DTI ratio below 40%
            - Close small existing loans before applying
            - Consolidate multiple loans if possible
            - Show proof of other assets and investments
            - Maintain emergency fund
            """)
        with col2:
            st.markdown("""
            **❌ Don'ts:**
            - Don't take new debt before application
            - Avoid high credit card balances
            - Don't ignore existing loan EMIs
            - Avoid loan default history
            """)
    
    # Documentation Tips
    with st.expander("📋 Documentation Checklist"):
        st.markdown("""
        **Essential Documents for Loan Application:**
        
        **Identity Proof (Any one):**
        - PAN Card (Mandatory)
        - Aadhaar Card
        - Voter ID
        - Passport
        - Driving License
        
        **Address Proof (Any one):**
        - Aadhaar Card
        - Passport
        - Utility bills (last 3 months)
        - Rental agreement
        
        **Income Proof:**
        - Last 3 years ITR filings
        - Last 6 months bank statements
        - Salary slips (last 3 months)
        - Form 16
        
        **Employment Proof:**
        - Employment certificate
        - Appointment letter
        - Latest salary revision letter
        
        **Property Documents (for secured loans):**
        - Property title deed
        - Tax receipts
        - Approved building plan
        - NOC from society
        """)
    
    # Loan Specific Tips
    with st.expander("🏦 Loan Application Strategy"):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            **✅ Smart Strategies:**
            - Choose appropriate loan amount (not exceeding 5x annual income)
            - Opt for longer tenure to reduce EMI burden
            - Compare interest rates across multiple lenders
            - Consider government schemes (MUDRA, PMAY, etc.)
            - Build relationship with bank before applying
            """)
        with col2:
            st.markdown("""
            **❌ Common Mistakes:**
            - Applying for maximum eligible amount
            - Ignoring processing fees and charges
            - Not checking prepayment terms
            - Applying without comparing offers
            - Missing fine print details
            """)
    
    # Special Schemes for India
    with st.expander("🇮🇳 Government Schemes for Loan Applicants"):
        st.markdown("""
        **Beneficial Government Schemes in India:**
        
        1. **Pradhan Mantri Awas Yojana (PMAY)**
           - Credit linked subsidy scheme for home loans
           - Interest subsidy up to 6.5%
           - Eligible for EWS/LIG/MIG categories
        
        2. **MUDRA Loan Scheme**
           - For small business loans
           - No collateral required
           - Loans up to ₹10 lakhs
        
        3. **Stand-Up India Scheme**
           - For SC/ST and women entrepreneurs
           - Loan amount between ₹10 lakhs to ₹1 crore
        
        4. **Credit Guarantee Fund Scheme**
           - For MSME loans without collateral
           - Coverage up to ₹2 crores
        
        5. **Education Loan Interest Subsidy**
           - For economically weaker sections
           - Interest subsidy during moratorium period
        """)
    
    # Common Mistakes to Avoid
    st.markdown("---")
    st.markdown("### ❌ Top 10 Mistakes That Lead to Loan Rejection")
    
    mistakes = [
        "1. **Poor Credit Score** - Below 650 CIBIL score significantly reduces chances",
        "2. **High Debt-to-Income Ratio** - EMI exceeding 50% of monthly income",
        "3. **Frequent Job Changes** - Less than 2 years in current job",
        "4. **Multiple Loan Applications** - Too many inquiries in short period",
        "5. **Incomplete Documentation** - Missing or outdated documents",
        "6. **Incorrect Information** - Discrepancies in application forms",
        "7. **Existing Loan Defaults** - History of delayed payments",
        "8. **Too Many Existing Loans** - High existing debt burden",
        "9. **Unstable Income Pattern** - Irregular income flow",
        "10. **Wrong Loan Product** - Mismatch between need and product"
    ]
    
    for mistake in mistakes:
        st.markdown(mistake)
    
    # Success Stories
    with st.expander("📈 Success Stories - How Others Improved Their Chances"):
        st.markdown("""
        **Case Study 1: Ramesh from Mumbai**
        - **Issue:** CIBIL 580, 3 existing loans
        - **Actions:** Closed 2 small loans, paid all dues on time for 6 months
        - **Result:** CIBIL improved to 720, loan approved within 2 weeks
        
        **Case Study 2: Priya from Bangalore**
        - **Issue:** High DTI ratio (65%)
        - **Actions:** Increased income through freelance work, paid off credit card debt
        - **Result:** DTI reduced to 35%, home loan approved with lower interest rate
        
        **Case Study 3: Amit from Delhi**
        - **Issue:** Self-employed with inconsistent income
        - **Actions:** Maintained 3 years of ITR, showed business growth, added co-applicant
        - **Result:** Business loan of ₹25 lakhs approved
        """)