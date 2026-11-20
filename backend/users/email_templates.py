"""
SmartMatch HTML Email Templates
Clean, professional emails that render well in Gmail, Outlook, Apple Mail.
"""


def base_template(title: str, content: str) -> str:
    """Wrap content in the base SmartMatch email template."""
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
</head>
<body style="margin:0;padding:0;background-color:#F1F5F9;font-family:Inter,Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#F1F5F9;padding:40px 20px;">
    <tr>
      <td align="center">
        <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;">

          <!-- Header -->
          <tr>
            <td style="background:linear-gradient(135deg,#1E3A5F,#2563EB);border-radius:16px 16px 0 0;padding:32px;text-align:center;">
              <h1 style="margin:0;color:#ffffff;font-size:24px;font-weight:700;letter-spacing:-0.5px;">
                ⚡ SmartMatch
              </h1>
              <p style="margin:8px 0 0;color:rgba(255,255,255,0.80);font-size:13px;">
                AI-Powered Job Matching for Pakistan IT Graduates
              </p>
            </td>
          </tr>

          <!-- Content -->
          <tr>
            <td style="background:#ffffff;padding:40px;border-left:1px solid #E2E8F0;border-right:1px solid #E2E8F0;">
              {content}
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:0 0 16px 16px;padding:24px;text-align:center;">
              <p style="margin:0;color:#94A3B8;font-size:12px;">
                SmartMatch — COMSATS University Islamabad, Wah Campus
              </p>
              <p style="margin:8px 0 0;color:#94A3B8;font-size:12px;">
                This email was sent because you registered on SmartMatch.
              </p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""


def btn(url: str, text: str, color: str = '#2563EB') -> str:
    return f"""
<div style="text-align:center;margin:32px 0;">
  <a href="{url}"
     style="background-color:{color};color:#ffffff;text-decoration:none;
            padding:14px 32px;border-radius:8px;font-weight:600;font-size:15px;
            display:inline-block;">
    {text}
  </a>
</div>
"""


def info_box(text: str, color: str = '#EFF6FF', border: str = '#BFDBFE', text_color: str = '#1D4ED8') -> str:
    return f"""
<div style="background:{color};border:1px solid {border};border-radius:8px;
            padding:16px 20px;margin:20px 0;">
  <p style="margin:0;color:{text_color};font-size:14px;line-height:1.6;">
    {text}
  </p>
</div>
"""


# ─────────────────────────────────────────
# EMAIL CONTENT BUILDERS
# ─────────────────────────────────────────

def verification_email_html(first_name: str, verification_url: str, expiry_hours: int) -> str:
    content = f"""
<h2 style="margin:0 0 8px;color:#0F172A;font-size:22px;font-weight:700;">
  Verify Your Email Address
</h2>
<p style="margin:0 0 24px;color:#64748B;font-size:15px;line-height:1.6;">
  Hi {first_name}, welcome to SmartMatch! Please verify your email address
  to activate your account and start getting AI-matched job recommendations.
</p>

{btn(verification_url, '✉ Verify My Email Address')}

{info_box(
    f'This verification link expires in <strong>{expiry_hours} hours</strong>. '
    f'If you did not create a SmartMatch account, you can safely ignore this email.'
)}

<p style="color:#94A3B8;font-size:13px;text-align:center;margin-top:24px;">
  Or copy this link into your browser:<br>
  <span style="color:#2563EB;word-break:break-all;font-size:12px;">{verification_url}</span>
</p>
"""
    return base_template('Verify Your SmartMatch Email', content)


def welcome_email_html(first_name: str, role: str, dashboard_url: str) -> str:
    if role == 'job_seeker':
        next_step = 'Upload your resume to get AI-powered job matches with SHAP explanations.'
        cta = 'Upload My Resume'
        extra = """
<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;padding:20px;margin:20px 0;">
  <h3 style="margin:0 0 12px;color:#166534;font-size:15px;">What happens next?</h3>
  <ol style="margin:0;padding-left:20px;color:#166534;font-size:14px;line-height:2;">
    <li>Upload your PDF resume</li>
    <li>AI extracts your skills automatically</li>
    <li>SBERT ranks jobs by semantic compatibility</li>
    <li>SHAP explains exactly why each job matched</li>
  </ol>
</div>
"""
    else:
        next_step = 'Post your first job listing to start receiving AI-matched candidates.'
        cta = 'Post My First Job'
        extra = """
<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;padding:20px;margin:20px 0;">
  <h3 style="margin:0 0 12px;color:#166534;font-size:15px;">What you get:</h3>
  <ol style="margin:0;padding-left:20px;color:#166534;font-size:14px;line-height:2;">
    <li>AI-ranked candidates by match score</li>
    <li>SHAP breakdown for every applicant</li>
    <li>Instant notifications on new applications</li>
    <li>Easy shortlist, interview, offer workflow</li>
  </ol>
</div>
"""

    content = f"""
<h2 style="margin:0 0 8px;color:#0F172A;font-size:22px;font-weight:700;">
  Welcome to SmartMatch, {first_name}! 🎉
</h2>
<p style="margin:0 0 24px;color:#64748B;font-size:15px;line-height:1.6;">
  Your email has been verified. {next_step}
</p>

{extra}

{btn(dashboard_url, cta, '#16A34A')}
"""
    return base_template('Welcome to SmartMatch!', content)


def password_reset_email_html(first_name: str, reset_url: str) -> str:
    content = f"""
<h2 style="margin:0 0 8px;color:#0F172A;font-size:22px;font-weight:700;">
  Reset Your Password
</h2>
<p style="margin:0 0 24px;color:#64748B;font-size:15px;line-height:1.6;">
  Hi {first_name}, we received a request to reset your SmartMatch password.
  Click the button below to set a new password.
</p>

{btn(reset_url, '🔑 Reset My Password', '#DC2626')}

{info_box(
    'This link expires in <strong>1 hour</strong>. '
    'If you did not request a password reset, ignore this email — your password will not change.',
    '#FEF2F2', '#FECACA', '#DC2626'
)}

<p style="color:#94A3B8;font-size:13px;text-align:center;margin-top:24px;">
  Or copy this link into your browser:<br>
  <span style="color:#2563EB;word-break:break-all;font-size:12px;">{reset_url}</span>
</p>
"""
    return base_template('Reset Your SmartMatch Password', content)


def application_received_email_html(
    employer_name: str,
    applicant_name: str,
    job_title: str,
    match_score: float | None,
    dashboard_url: str,
) -> str:
    score_html = ''
    if match_score is not None:
        score_color = '#16A34A' if match_score >= 70 else '#D97706' if match_score >= 40 else '#DC2626'
        score_html = f"""
<div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;
            padding:20px;margin:20px 0;text-align:center;">
  <p style="margin:0 0 4px;color:#64748B;font-size:13px;">AI Match Score</p>
  <p style="margin:0;color:{score_color};font-size:36px;font-weight:700;">{round(match_score)}%</p>
  <p style="margin:4px 0 0;color:#94A3B8;font-size:12px;">
    SBERT semantic compatibility score
  </p>
</div>
"""

    content = f"""
<h2 style="margin:0 0 8px;color:#0F172A;font-size:22px;font-weight:700;">
  New Application Received! 📬
</h2>
<p style="margin:0 0 24px;color:#64748B;font-size:15px;line-height:1.6;">
  Hi {employer_name}, <strong>{applicant_name}</strong> has applied to your
  <strong>{job_title}</strong> position.
</p>

{score_html}

<p style="color:#64748B;font-size:14px;line-height:1.6;">
  Log in to your SmartMatch employer dashboard to review the full AI analysis,
  SHAP skill breakdown, and decide whether to shortlist this candidate.
</p>

{btn(dashboard_url, '👥 View Candidate', '#2563EB')}
"""
    return base_template(f'New Application: {job_title}', content)


def status_changed_email_html(
    applicant_name: str,
    job_title: str,
    company: str,
    new_status: str,
    dashboard_url: str,
) -> str:
    status_config = {
        'shortlisted':  ('🌟 You Have Been Shortlisted!',      '#16A34A', 'Congratulations! You stood out from the competition.'),
        'interviewing': ('📅 Interview Invitation',              '#2563EB', 'The employer wants to schedule an interview with you.'),
        'offered':      ('🎉 Job Offer Received!',              '#16A34A', 'Congratulations! You have received a job offer.'),
        'rejected':     ('📋 Application Update',               '#64748B', 'Thank you for your interest. Keep applying — the right match is out there.'),
    }
    emoji_title, color, subtitle = status_config.get(new_status, ('📋 Application Update', '#64748B', ''))

    content = f"""
<h2 style="margin:0 0 8px;color:#0F172A;font-size:22px;font-weight:700;">
  {emoji_title}
</h2>
<p style="margin:0 0 24px;color:#64748B;font-size:15px;line-height:1.6;">
  Hi {applicant_name}, your application for <strong>{job_title}</strong>
  at <strong>{company}</strong> has been updated.
</p>

<div style="background:#F8FAFC;border:2px solid {color};border-radius:8px;
            padding:20px;margin:20px 0;text-align:center;">
  <p style="margin:0 0 4px;color:#64748B;font-size:13px;">New Status</p>
  <p style="margin:0;color:{color};font-size:24px;font-weight:700;text-transform:capitalize;">
    {new_status}
  </p>
  <p style="margin:8px 0 0;color:#64748B;font-size:14px;">{subtitle}</p>
</div>

{btn(dashboard_url, '📋 View My Applications', color)}
"""
    return base_template(f'Application Update: {job_title}', content)


def resume_processed_email_html(first_name: str, skills_count: int, dashboard_url: str) -> str:
    content = f"""
<h2 style="margin:0 0 8px;color:#0F172A;font-size:22px;font-weight:700;">
  Your Resume Has Been Analysed! 🤖
</h2>
<p style="margin:0 0 24px;color:#64748B;font-size:15px;line-height:1.6;">
  Hi {first_name}, our AI pipeline has finished analysing your resume.
</p>

<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;
            padding:24px;margin:20px 0;text-align:center;">
  <p style="margin:0 0 4px;color:#166534;font-size:13px;">Skills Extracted</p>
  <p style="margin:0;color:#16A34A;font-size:48px;font-weight:700;">{skills_count}</p>
  <p style="margin:4px 0 0;color:#166534;font-size:14px;">
    Using SpaCy NLP + 500+ IT skill taxonomy
  </p>
</div>

<p style="color:#64748B;font-size:14px;line-height:1.6;">
  SBERT is now ranking all active IT jobs by semantic compatibility with your profile.
  Check your dashboard to see your personalised match results with SHAP explanations.
</p>

{btn(dashboard_url, '🎯 View My Matches', '#16A34A')}
"""
    return base_template('Resume Analysis Complete', content)