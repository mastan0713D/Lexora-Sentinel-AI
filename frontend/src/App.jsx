
import { useState } from 'react'
import {
  ShieldCheck, LayoutDashboard, FileText, AlertTriangle,
  ClipboardList, Clock, Settings, Search, Bell, Upload,
  ChevronRight, Menu, X, Sparkles, Activity, Scale,
  CheckCircle2, Lock, ArrowUpRight, FileSearch, CalendarDays
} from 'lucide-react'
import './App.css'


const navigation = [
  { label: 'Overview', icon: LayoutDashboard, group: 'WORKSPACE' },
  { label: 'Contract Analysis', icon: FileSearch, group: 'WORKSPACE' },
  { label: 'Risk Intelligence', icon: AlertTriangle, group: 'INTELLIGENCE' },
  { label: 'Obligation Management', icon: ClipboardList, group: 'INTELLIGENCE' },
  { label: 'Deadline Intelligence', icon: Clock, group: 'INTELLIGENCE' },
  { label: 'Human Review', icon: Scale, group: 'GOVERNANCE' },
  { label: 'Clause Amendments', icon: FileText, group: 'GOVERNANCE' },
  { label: 'Reports', icon: FileText, group: 'GOVERNANCE' },
  { label: 'Settings', icon: Settings, group: 'SYSTEM' },
]


function formatValue(value) {
  if (value === null || value === undefined || value === '') {
    return 'Not available'
  }

  if (typeof value === 'object') {
    return JSON.stringify(value, null, 2)
  }

  return String(value)
}


function ResultList({ title, items }) {
  const isClause = title.includes('Clauses')
  const isGemini = title.includes('Gemini')
  const isRisk = title.includes('Risk Findings')
  const isObligation =
    title.includes('Obligations') ||
    title.includes('Deadline Evidence')

  function showValue(value, fallback = 'Not specified in contract') {
    if (value === null || value === undefined || value === '') {
      return fallback
    }

    if (Array.isArray(value)) {
      return value.length ? value.join(', ') : fallback
    }

    if (typeof value === 'object') {
      return JSON.stringify(value, null, 2)
    }

    return String(value)
  }

  function StatusBadge({ value, warning = false }) {
    return (
      <span className={`result-badge ${warning ? 'warning' : 'neutral'}`}>
        {showValue(value, 'Not available')}
      </span>
    )
  }

  if (!items?.length) {
    return (
      <div className="result-list">
        <h3>{title} (0)</h3>
        <p className="muted-note">
          No records returned by the backend.
        </p>
      </div>
    )
  }

  return (
    <div className="result-list">
      <h3>{title} ({items.length})</h3>

      <div className="result-card-list">
        {items.map((item, index) => {
          const analysis = item.analysis || {}
          const lifecycle = item.lifecycle_intelligence || {}
          const renewal = item.renewal_intelligence || {}
          const deadline = item.deadline_intelligence || []
          const riskAssessment = item.risk_assessment || {}
          const recommendationData = item.risk_recommendations || {}
          const recommendations = recommendationData.recommendations || []
          const comparisons = item.rule_comparisons || []
          const sourceReferences = item.source_references || []

          const uncertain =
            item.uncertainty === true ||
            analysis.uncertainty === true ||
            item.classification_uncertainty === true

          return (
            <article className="intelligence-card" key={item.clause_id || item.obligation_id || index}>
              <div className="intelligence-card-header">
                <div>
                  <span className="card-eyebrow">
                    {isClause
                      ? 'EXTRACTED CONTRACT CLAUSE'
                      : isGemini
                        ? 'AI CLAUSE ANALYSIS'
                        : isObligation
                          ? 'CONTRACT OBLIGATION'
                          : 'CONTRACT FINDING'}
                  </span>

                  <h4>
                    {showValue(
                      item.heading ||
                      item.clause_id ||
                      item.obligation_id ||
                      item.title,
                      `${title} ${index + 1}`
                    )}
                  </h4>
                </div>

                <StatusBadge
                  value={
                    isRisk
                      ? riskAssessment.risk_level || riskAssessment.risk_status || 'Not assessed'
                      : isGemini
                        ? item.review_required
                        ? 'Review Required'
                        : 'Analyzed'
                      : isObligation
                        ? lifecycle.status || 'Pending'
                        : uncertain
                          ? 'Uncertain'
                          : 'Extracted'
                  }
                  warning={
                    uncertain ||
                    item.review_required === true ||
                    (isRisk && riskAssessment.requires_human_review === true)
                  }
                />
              </div>

              {isClause && (
                <>
                  <div className="intelligence-field">
                    <span>Clause Category</span>
                    <strong>{showValue(item.category)}</strong>
                  </div>

                  <div className="intelligence-description">
                    <span>Original Contract Text</span>
                    <p>{showValue(item.text)}</p>
                  </div>

                  <div className="intelligence-card-footer">
                    <span>Page: {showValue(item.page_number)}</span>
                    <span>Clause ID: {showValue(item.clause_id)}</span>
                  </div>
                </>
              )}

              {isGemini && (
                <>
                  <div className="intelligence-field">
                    <span>AI Classification</span>
                    <strong>{showValue(analysis.category)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Responsible Party</span>
                    <strong>{showValue(analysis.responsible_party)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Beneficiary</span>
                    <strong>{showValue(analysis.beneficiary)}</strong>
                  </div>

                  <div className="intelligence-description">
                    <span>AI Explanation</span>
                    <p>{showValue(analysis.explanation)}</p>
                  </div>

                  <div className="intelligence-card-footer">
                    <span>
                      Uncertainty: {String(analysis.uncertainty ?? 'Unknown')}
                    </span>
                    <span>
                      Human Review: {item.review_required ? 'Required' : 'Not flagged'}
                    </span>
                  </div>
                </>
              )}

              {isObligation && (
                <>
                  <div className="intelligence-description">
                    <span>Obligation Description</span>
                    <p>{showValue(item.description)}</p>
                  </div>

                  <div className="intelligence-field">
                    <span>Classification</span>
                    <strong>{showValue(item.obligation_classification)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Responsible Party</span>
                    <strong>{showValue(item.responsible_party)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Beneficiary</span>
                    <strong>{showValue(item.beneficiary)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Due Date</span>
                    <strong>{showValue(item.due_date)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Lifecycle Status</span>
                    <strong>{showValue(lifecycle.status)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Renewal Type</span>
                    <strong>{showValue(renewal.renewal_type)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Initial Agreement Term</span>
                    <strong>{showValue(renewal.initial_term)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Renewal Condition</span>
                    <strong>{showValue(renewal.renewal_condition)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Notice Deadline Status</span>
                    <strong>{showValue(renewal.notice_deadline_status)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Deadline Records</span>
                    <strong>{deadline.length}</strong>
                  </div>

                  <div className="intelligence-card-footer">
                    <span>Source: {showValue(item.source_clause)}</span>
                    <span>Page: {showValue(item.page_number)}</span>
                  </div>

                  {uncertain && (
                    <p className="intelligence-warning">
                      This obligation contains uncertain or incomplete information
                      and requires careful human verification.
                    </p>
                  )}
                </>
              )}

              {isRisk && (
                <>
                  <div className="intelligence-field">
                    <span>Clause Category</span>
                    <strong>{showValue(item.category)}</strong>
                  </div>

                  <div className="intelligence-description">
                    <span>Contract Evidence</span>
                    <p>{showValue(item.contract_evidence)}</p>
                  </div>

                  <div className="intelligence-field">
                    <span>Risk Assessment Status</span>
                    <strong>{showValue(riskAssessment.risk_status)}</strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Risk Score</span>
                    <strong>
                      {riskAssessment.risk_score ?? 'Not assessed'} / 100
                    </strong>
                  </div>

                  <div className="intelligence-field">
                    <span>Risk Level</span>
                    <strong>{showValue(riskAssessment.risk_level)}</strong>
                  </div>

                  <div className="intelligence-description">
                    <span>Risk Explanation</span>
                    <p>{showValue(riskAssessment.reason)}</p>
                  </div>

                  <div className="intelligence-description">
                    <span>Approved Playbook Evidence</span>
                    {item.playbook_evidence?.length ? (
                      item.playbook_evidence.map((evidence, i) => (
                        <p key={i}>{evidence}</p>
                      ))
                    ) : (
                      <p>No approved playbook evidence available.</p>
                    )}
                  </div>

                  <div className="intelligence-description">
                    <span>Rule Comparisons</span>
                    {comparisons.length ? (
                      comparisons.map((comparison, i) => (
                        <div key={i}>
                          <strong>{comparison.rule_id}</strong>
                          <p>
                            Status: {comparison.comparison_status}
                          </p>
                          <p>
                            {showValue(comparison.explanation)}
                          </p>
                        </div>
                      ))
                    ) : (
                      <p>No rule comparisons available.</p>
                    )}
                  </div>

                  <div className="intelligence-description">
                    <span>Assessed Policy Rules</span>
                    {riskAssessment.assessed_rules?.length ? (
                      riskAssessment.assessed_rules.map((rule, i) => (
                        <p key={i}>
                          {rule.rule_id} — {rule.risk_points} points
                          {' | '}
                          {rule.policy_version}
                        </p>
                      ))
                    ) : (
                      <p>No eligible assessed rules.</p>
                    )}
                  </div>

                  <div className="intelligence-description">
                    <span>Reviewer Recommendations</span>

                    {recommendationData.recommendation_status === 'GENERATED' &&
                    recommendations.length ? (
                      recommendations.map((recommendation, i) => (
                        <div key={i}>
                          <strong>{recommendation.rule_id}</strong>
                          <p>{recommendation.reviewer_action}</p>
                          <p>
                            Comparison: {recommendation.comparison_status}
                          </p>
                        </div>
                      ))
                    ) : (
                      <p>
                        {recommendationData.reason ||
                          'Recommendations are not available. Manual review is required.'}
                      </p>
                    )}
                  </div>

                  <div className="intelligence-description">
                    <span>Evidence Source References</span>
                    {sourceReferences.length ? (
                      sourceReferences.map((source, i) => (
                        <p key={i}>
                          Rule: {showValue(source.rule_id)}
                          {' | '}
                          Document: {showValue(source.document_id)}
                          {' | '}
                          Page: {showValue(source.page_number)}
                          {' | '}
                          Chunk: {showValue(source.chunk_id)}
                        </p>
                      ))
                    ) : (
                      <p>No source references available.</p>
                    )}
                  </div>

                  <div className="intelligence-card-footer">
                    <span>
                      Human Review: {riskAssessment.requires_human_review
                        ? 'Required'
                        : 'Not required'}
                    </span>
                    <span>
                      Policy: {showValue(riskAssessment.policy_version)}
                    </span>
                  </div>
                </>
              )}

              {!isClause && !isGemini && !isObligation && !isRisk && (
                <pre>{formatValue(item)}</pre>
              )}
            </article>
          )
        })}
      </div>
    </div>
  )
}


function FinalReport({ report }) {
  if (!report || Object.keys(report).length === 0) return null

  const clauses = Array.isArray(report.clauses) ? report.clauses : []
  const deviations = Array.isArray(report.deviations) ? report.deviations : []
  const obligations = Array.isArray(report.obligations) ? report.obligations : []
  const recommendations = Array.isArray(report.risk_recommendations)
    ? report.risk_recommendations
    : []
  const risk = report.risk_summary || {}

  const assessed = Number(risk.assessed_findings ?? 0)
  const unassessed = Number(risk.unassessed_findings ?? 0)
  const requiresReview = Number(risk.findings_requiring_human_review ?? 0)
  const isApproved = report.human_decision === 'APPROVED'
  const needsAttention = unassessed > 0 || requiresReview > 0

  const value = (item, fallback = 'Not available') => {
    if (item === null || item === undefined || item === '') return fallback
    if (typeof item === 'boolean') return item ? 'Yes' : 'No'
    if (Array.isArray(item)) return item.length ? item.join(', ') : fallback
    if (typeof item === 'object') return fallback
    return String(item)
  }

  const date = (item) => {
    if (!item) return 'Not available'
    const parsed = new Date(item)
    return Number.isNaN(parsed.getTime())
      ? String(item)
      : parsed.toLocaleString()
  }

  const displayList = (items, emptyMessage, renderItem) => (
    items.length
      ? items.map(renderItem)
      : <p className="report-empty">{emptyMessage}</p>
  )

  return (
    <section className="final-report">
      {/* REPORT HEADER */}
      <header className="final-report-header">
        <div className="report-brand">
          <div className="report-brand-icon">
            <ShieldCheck size={25} />
          </div>
          <div>
            <span className="section-kicker">
              LEXORA SENTINEL AI · OFFICIAL REVIEW
            </span>
            <h2>Contract Review Report</h2>
            <p>Evidence-first contract intelligence and reviewer assessment</p>
          </div>
        </div>

        <div className="final-report-actions">
          <span className={isApproved ? 'report-approved' : 'report-status'}>
            <CheckCircle2 size={16} />
            {value(report.human_decision)}
          </span>
          <button
            type="button"
            className="report-print-button"
            onClick={() => window.print()}
          >
            <FileText size={16} />
            Print / Save PDF
          </button>
        </div>
      </header>

      {/* CONTRACT METADATA */}
      <div className="report-meta-grid">
        <div>
          <span>Matter ID</span>
          <strong>{value(report.matter_id)}</strong>
        </div>
        <div>
          <span>Contract ID</span>
          <strong>{value(report.contract_id)}</strong>
        </div>
        <div>
          <span>Validation</span>
          <strong>{value(report.validation_status)}</strong>
        </div>
        <div>
          <span>Report Generated</span>
          <strong>{date(report.generated_at)}</strong>
        </div>
      </div>

      {/* IMPORTANT REVIEW NOTICE */}
      {needsAttention && (
        <div className="report-attention">
          <AlertTriangle size={21} />
          <div>
            <strong>Further assessment required</strong>
            <p>
              Human approval has been recorded, but {unassessed} finding(s)
              remain unassessed and {requiresReview} finding(s) are flagged
              for human review. Approval does not mean these risks have
              been eliminated or resolved.
            </p>
          </div>
        </div>
      )}

      {/* 01 EXECUTIVE SUMMARY */}
      <div className="report-section">
        <div className="report-section-heading">
          <span>01</span>
          <div>
            <h3>Executive Summary</h3>
            <p>Overview of the contract intelligence assessment</p>
          </div>
        </div>

        <div className="report-stat-grid">
          <div className="report-stat">
            <strong>{clauses.length}</strong>
            <span>Extracted Clauses</span>
          </div>
          <div className="report-stat">
            <strong>{deviations.length}</strong>
            <span>Risk Findings</span>
          </div>
          <div className="report-stat">
            <strong>{obligations.length}</strong>
            <span>Obligations</span>
          </div>
          <div className="report-stat">
            <strong>{assessed}</strong>
            <span>Assessed Findings</span>
          </div>
        </div>

        <div className="report-summary-note">
          <strong>Risk assessment status</strong>
          <p>{value(risk.overall_status)}</p>

          <div className="report-summary-details">
            <span>Assessed: {assessed}</span>
            <span>Unassessed: {unassessed}</span>
            <span>Human review required: {requiresReview}</span>
          </div>

          <p className="report-disclaimer">
            Assessment figures reflect the data returned by the review
            workflow. Unassessed findings must not be interpreted as
            low-risk or cleared findings.
          </p>
        </div>
      </div>

      {/* 02 CONTRACT CLAUSES */}
      <div className="report-section">
        <div className="report-section-heading">
          <span>02</span>
          <div>
            <h3>Contract Clauses</h3>
            <p>Extracted clauses and original contract evidence</p>
          </div>
        </div>

        {displayList(
          clauses,
          'No clause records available.',
          (clause, index) => (
            <article className="report-detail-card" key={clause.clause_id || index}>
              <div className="report-detail-top">
                <strong>
                  {value(clause.heading, `Clause ${index + 1}`)}
                </strong>
                <span>{value(clause.category)}</span>
              </div>

              <div className="report-evidence">
                <strong>Original Contract Text</strong>
                <p>{value(clause.text)}</p>
              </div>

              <div className="report-card-footer">
                <span>Clause ID: {value(clause.clause_id)}</span>
                <span>Page: {value(clause.page_number)}</span>
              </div>
            </article>
          )
        )}
      </div>

      {/* 03 RISK FINDINGS */}
      <div className="report-section">
        <div className="report-section-heading">
          <span>03</span>
          <div>
            <h3>Risk Findings & Assessment</h3>
            <p>Contract deviations, evidence and policy-based assessment</p>
          </div>
        </div>

        {displayList(
          deviations,
          'No risk findings available.',
          (finding, index) => {
            const assessment = finding.risk_assessment || {}
            const evidence = finding.contract_evidence
            const playbookEvidence = Array.isArray(finding.playbook_evidence)
              ? finding.playbook_evidence
              : []

            return (
              <article className="report-detail-card" key={finding.clause_id || index}>
                <div className="report-detail-top">
                  <strong>
                    {value(
                      finding.heading || finding.clause_id,
                      `Finding ${index + 1}`
                    )}
                  </strong>
                  <span className={
                    assessment.risk_status === 'ASSESSED'
                      ? 'report-risk-assessed'
                      : 'report-risk-unassessed'
                  }>
                    {value(assessment.risk_level, 'Not assessed')}
                  </span>
                </div>

                <div className="report-field-grid">
                  <div>
                    <span>Category</span>
                    <strong>{value(finding.category)}</strong>
                  </div>
                  <div>
                    <span>Risk Score</span>
                    <strong>
                      {assessment.risk_score ?? 'Not assessed'}
                      {assessment.risk_score !== undefined ? ' / 100' : ''}
                    </strong>
                  </div>
                  <div>
                    <span>Assessment Status</span>
                    <strong>{value(assessment.risk_status)}</strong>
                  </div>
                  <div>
                    <span>Human Review</span>
                    <strong>
                      {assessment.requires_human_review ? 'Required' : 'Not flagged'}
                    </strong>
                  </div>
                </div>

                <div className="report-evidence">
                  <strong>Contract Evidence</strong>
                  <p>{value(evidence)}</p>
                </div>

                <div className="report-evidence">
                  <strong>Assessment Explanation</strong>
                  <p>{value(assessment.reason)}</p>
                </div>

                <div className="report-evidence">
                  <strong>Approved Playbook Evidence</strong>
                  {playbookEvidence.length ? (
                    playbookEvidence.map((item, i) => (
                      <p key={i}>{value(item)}</p>
                    ))
                  ) : (
                    <p>No approved playbook evidence available.</p>
                  )}
                </div>

                {finding.rule_comparisons?.length > 0 && (
                  <div className="report-evidence">
                    <strong>Rule Comparisons</strong>
                    {finding.rule_comparisons.map((comparison, i) => (
                      <div className="report-comparison" key={i}>
                        <strong>{value(comparison.rule_id)}</strong>
                        <span>
                          {value(comparison.comparison_status)}
                        </span>
                        <p>{value(comparison.explanation)}</p>
                      </div>
                    ))}
                  </div>
                )}
              </article>
            )
          }
        )}
      </div>

      {/* 04 RECOMMENDATIONS */}
      <div className="report-section">
        <div className="report-section-heading">
          <span>04</span>
          <div>
            <h3>Reviewer Recommendations</h3>
            <p>Recommended actions based on available evidence</p>
          </div>
        </div>

        {displayList(
          recommendations,
          'No recommendation records available.',
          (group, index) => {
            const actions = Array.isArray(group.recommendations)
              ? group.recommendations
              : []

            return (
              <article className="report-detail-card" key={group.clause_id || index}>
                <div className="report-detail-top">
                  <strong>{value(group.category, `Recommendation ${index + 1}`)}</strong>
                  <span>{value(group.recommendation_status)}</span>
                </div>

                {actions.length ? actions.map((item, i) => (
                  <div className="report-recommendation" key={i}>
                    <div className="report-recommendation-heading">
                      <strong>{value(item.rule_id, 'Policy rule')}</strong>
                      <span>{value(item.comparison_status)}</span>
                    </div>
                    <p>{value(item.reviewer_action)}</p>
                    <small>
                      Human review: {item.requires_human_review ? 'Required' : 'Not flagged'}
                    </small>
                  </div>
                )) : (
                  <div className="report-evidence">
                    <strong>Recommendation unavailable</strong>
                    <p>{value(group.reason)}</p>
                  </div>
                )}

                {group.requires_human_review && (
                  <p className="report-review-note">
                    <AlertTriangle size={14} />
                    Human review is required for this recommendation.
                  </p>
                )}
              </article>
            )
          }
        )}
      </div>

      {/* 05 OBLIGATIONS */}
      <div className="report-section">
        <div className="report-section-heading">
          <span>05</span>
          <div>
            <h3>Obligation Management</h3>
            <p>Extracted contractual duties, deadlines and renewal information</p>
          </div>
        </div>

        {displayList(
          obligations,
          'No obligation records available.',
          (item, index) => {
            const lifecycle = item.lifecycle_intelligence || {}
            const renewal = item.renewal_intelligence || {}
            const deadlines = Array.isArray(item.deadline_intelligence)
              ? item.deadline_intelligence
              : []

            return (
              <article className="report-detail-card" key={item.obligation_id || index}>
                <div className="report-detail-top">
                  <strong>
                    {value(item.obligation_id, `Obligation ${index + 1}`)}
                  </strong>
                  <span>{value(lifecycle.status, 'Pending')}</span>
                </div>

                <div className="report-evidence">
                  <strong>Obligation Description</strong>
                  <p>{value(item.description)}</p>
                </div>

                <div className="report-field-grid">
                  <div>
                    <span>Classification</span>
                    <strong>{value(item.obligation_classification)}</strong>
                  </div>
                  <div>
                    <span>Responsible Party</span>
                    <strong>{value(item.responsible_party)}</strong>
                  </div>
                  <div>
                    <span>Beneficiary</span>
                    <strong>{value(item.beneficiary)}</strong>
                  </div>
                  <div>
                    <span>Due Date</span>
                    <strong>{value(item.due_date, 'Not specified')}</strong>
                  </div>
                  <div>
                    <span>Lifecycle Status</span>
                    <strong>{value(lifecycle.status)}</strong>
                  </div>
                  <div>
                    <span>Renewal Type</span>
                    <strong>{value(renewal.renewal_type, 'Unknown')}</strong>
                  </div>
                  <div>
                    <span>Initial Agreement Term</span>
                    <strong>{value(renewal.initial_term)}</strong>
                  </div>
                  <div>
                    <span>Renewal Condition</span>
                    <strong>{value(renewal.renewal_condition)}</strong>
                  </div>
                  <div>
                    <span>Notice Deadline Status</span>
                    <strong>{value(renewal.notice_deadline_status)}</strong>
                  </div>
                  <div>
                    <span>Deadline Records</span>
                    <strong>{deadlines.length}</strong>
                  </div>
                </div>

                <div className="report-card-footer">
                  <span>Source Clause: {value(item.source_clause)}</span>
                  <span>Page: {value(item.page_number)}</span>
                </div>

                {(renewal.renewal_type === 'UNKNOWN' ||
                  renewal.notice_deadline_status === 'NEEDS_REVIEW' ||
                  !item.due_date) && (
                  <p className="report-review-note">
                    <AlertTriangle size={14} />
                    Some obligation details are missing or require verification.
                    Do not treat unknown dates or renewal conditions as confirmed.
                  </p>
                )}
              </article>
            )
          }
        )}
      </div>

      {/* 06 AUDIT TRAIL */}
      <div className="report-section">
        <div className="report-section-heading">
          <span>06</span>
          <div>
            <h3>Human Review & Audit Trail</h3>
            <p>Recorded reviewer decision and validation details</p>
          </div>
        </div>

        <div className="report-audit-grid">
          <div>
            <span>Decision</span>
            <strong>{value(report.human_decision)}</strong>
          </div>
          <div>
            <span>Reviewer Identity</span>
            <strong>{value(report.reviewer_id)}</strong>
          </div>
          <div>
            <span>Validation Status</span>
            <strong>{value(report.validation_status)}</strong>
          </div>
          <div>
            <span>Review Timestamp</span>
            <strong>{date(report.review_timestamp)}</strong>
          </div>
          <div>
            <span>Report Generated</span>
            <strong>{date(report.generated_at)}</strong>
          </div>
        </div>

        <div className="report-evidence">
          <strong>Reviewer Comments</strong>
          <p>{value(report.reviewer_comments, 'No reviewer comments provided.')}</p>
        </div>
      </div>

      {/* REPORT DISCLAIMER AND FOOTER */}
      <div className="report-disclaimer-box">
        <strong>Important Review Notice</strong>
        <p>
          This report presents extracted contract information, automated
          intelligence outputs and the recorded human review decision.
          Automated assessments may be incomplete. Unassessed findings,
          missing information and items requiring human review must be
          independently evaluated before relying on them for legal or
          business decisions.
        </p>
      </div>

      <footer className="report-footer">
        <ShieldCheck size={24} />
        <div>
          <strong>LEXORA SENTINEL AI</strong>
          <p>Evidence-first contract intelligence · Human-reviewed decision</p>
        </div>
      </footer>
    </section>
  )
}


function App() {
  const [active, setActive] = useState('Overview')
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [file, setFile] = useState(null)
  const [matterId, setMatterId] = useState('')
  const [contractId, setContractId] = useState('')
  const [apiToken, setApiToken] = useState('')
  const [showToken, setShowToken] = useState(false)

  const [threadId, setThreadId] = useState('')
  const [review, setReview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [amendmentMethod, setAmendmentMethod] = useState('manual')
  const [amendmentDraft, setAmendmentDraft] = useState('')
  const [amendmentPurpose, setAmendmentPurpose] = useState('Add protection for customer data and confidential business information')
  const [amendmentDuration, setAmendmentDuration] = useState('3 years after termination')
  const [amendmentOriginalClause, setAmendmentOriginalClause] = useState('')
  const [amendmentContractText, setAmendmentContractText] = useState('')
  const [amendmentRecord, setAmendmentRecord] = useState(null)
  const [amendmentList, setAmendmentList] = useState([])
  const [amendmentBusy, setAmendmentBusy] = useState(false)

  const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

  async function apiRequest(path, options = {}) {
    const response = await fetch(`${API}${path}`, {
      ...options,
      headers: {
        Authorization: `Bearer ${apiToken}`,
        ...(options.headers || {}),
      },
    })

    const data = await response.json().catch(() => ({}))

    if (!response.ok) {
      throw new Error(data.detail || `Request failed (${response.status})`)
    }

    return data
  }

  
async function startAnalysis(event) {
  event.preventDefault()
  setError('')
  setMessage('')
  setReview(null)

  if (!file || !matterId.trim() || !contractId.trim() || !apiToken.trim()) {
    setError('Please provide the PDF, matter ID, contract ID and reviewer token.')
    return
  }

  if (file.size > 10 * 1024 * 1024) {
    setError('PDF size must not exceed 10 MB.')
    return
  }

  setLoading(true)

  try {
    const formData = new FormData()
    formData.append('matter_id', matterId.trim())
    formData.append('contract_id', contractId.trim())
    formData.append('file', file)

    const data = await apiRequest('/review/upload', {
      method: 'POST',
      body: formData,
    })

    setThreadId(data.thread_id)

    // Retrieve complete analysis details from the backend.
    const fullReview = await apiRequest(
      `/review/${encodeURIComponent(data.thread_id)}`
    )

    setReview({
      ...data,
      ...fullReview,
    })

    setMessage(
      `Contract uploaded successfully. Workflow status: ${data.workflow_status || 'Processing'}`
    )

    setActive('Human Review')
  } catch (err) {
    setError(err.message)
  } finally {
    setLoading(false)
  }
}

  async function loadReview() {
    if (!threadId.trim()) {
      setError('Enter a review thread ID.')
      return
    }

    setLoading(true)
    setError('')
    setMessage('')

    try {
      const data = await apiRequest(`/review/${encodeURIComponent(threadId)}`)
      setReview(data)
      setMessage('Review information loaded successfully.')
      setActive('Human Review')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function submitDecision(decision) {
    if (!threadId.trim()) return

    const comments = window.prompt(
      decision === 'APPROVED'
        ? 'Optional reviewer comments:'
        : 'Please enter reviewer comments:'
    )

    if (comments === null) return

    if (decision !== 'APPROVED' && !comments.trim()) {
      setError('Comments are required for rejection or requested changes.')
      return
    }

    setLoading(true)
    setError('')

    try {
      const data = await apiRequest(
        `/review/${encodeURIComponent(threadId)}/decision`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ decision, comments }),
        }
      )

      setMessage(`Decision submitted: ${data.human_decision || decision}`)
      await loadReview()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }


  const amendmentMatter = review?.matter_id || matterId
  const amendmentContract = review?.contract_id || contractId
  const amendmentSourceText = review?.contract_text || amendmentContractText

  function findExistingConfidentialityClause() {
    if (amendmentOriginalClause.trim()) return amendmentOriginalClause
    return (review?.clauses || [])
      .filter(item => `${item.category || ''} ${item.heading || ''} ${item.text || ''}`.toLowerCase().includes('confidential'))
      .map(item => item.text || item.heading || '')
      .filter(Boolean)
      .join('\n\n')
  }

  async function refreshAmendments() {
    if (!amendmentMatter || !amendmentContract) {
      setError('Load a contract review or enter the matter and contract IDs first.')
      return
    }
    setAmendmentBusy(true)
    try {
      const query = new URLSearchParams({
        matter_id: amendmentMatter,
        contract_id: amendmentContract,
      })
      const data = await apiRequest(`/amendments?${query.toString()}`)
      setAmendmentList(data.items || [])
      setMessage('Amendment drafts loaded.')
    } catch (err) {
      setError(err.message)
    } finally {
      setAmendmentBusy(false)
    }
  }

  async function createAmendment() {
    setError('')
    setMessage('')
    if (!apiToken.trim()) {
      setError('Enter the reviewer API token in the Overview workspace first.')
      return
    }
    if (!amendmentMatter || !amendmentContract) {
      setError('Matter ID and Contract ID are required. Load a contract review first.')
      return
    }
    if (amendmentMethod === 'manual' && amendmentDraft.trim().length < 20) {
      setError('Enter at least 20 characters for the manual clause.')
      return
    }
    if (amendmentMethod === 'ai' && amendmentPurpose.trim().length < 5) {
      setError('Describe what the additional clause should protect.')
      return
    }

    setAmendmentBusy(true)
    try {
      const common = {
        matter_id: amendmentMatter,
        contract_id: amendmentContract,
        original_clause: findExistingConfidentialityClause(),
        contract_text: amendmentSourceText,
        purpose: amendmentPurpose,
        duration: amendmentDuration,
      }
      const payload = amendmentMethod === 'manual'
        ? { ...common, proposed_clause: amendmentDraft }
        : {
            ...common,
            requirements: [
              'Protect confidential customer and business information',
              'Prevent unauthorized disclosure',
              amendmentDuration ? `State the requested duration: ${amendmentDuration}` : '',
            ].filter(Boolean),
          }

      const result = await apiRequest(
        amendmentMethod === 'manual' ? '/amendments/manual' : '/amendments/ai',
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        }
      )
      setAmendmentRecord(result)
      setAmendmentDraft(result.proposed_clause || '')
      setMessage(`Amendment #${result.id} saved as a draft. It is not yet approved.`)
      await refreshAmendments()
    } catch (err) {
      setError(err.message)
    } finally {
      setAmendmentBusy(false)
    }
  }

  async function saveAmendmentEdit() {
    if (!amendmentRecord) return
    setAmendmentBusy(true)
    setError('')
    try {
      const result = await apiRequest(`/amendments/${amendmentRecord.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          proposed_clause: amendmentDraft,
          purpose: amendmentPurpose,
          duration: amendmentDuration,
        }),
      })
      setAmendmentRecord(result)
      setMessage('Draft updated. Submit it for reviewer approval when ready.')
      await refreshAmendments()
    } catch (err) {
      setError(err.message)
    } finally {
      setAmendmentBusy(false)
    }
  }

  async function submitAmendmentForReview() {
    if (!amendmentRecord) return
    setAmendmentBusy(true)
    setError('')
    try {
      const result = await apiRequest(`/amendments/${amendmentRecord.id}/submit-review`, {
        method: 'POST',
      })
      setAmendmentRecord(result)
      setMessage('Amendment submitted for human review.')
      await refreshAmendments()
    } catch (err) {
      setError(err.message)
    } finally {
      setAmendmentBusy(false)
    }
  }

  async function decideAmendment(decision) {
    if (!amendmentRecord) return
    const comments = window.prompt(
      decision === 'APPROVED' ? 'Optional reviewer comments:' : 'Please explain the rejection or requested changes:'
    )
    if (comments === null) return
    if (decision !== 'APPROVED' && !comments.trim()) {
      setError('Comments are required for rejection or requested changes.')
      return
    }
    setAmendmentBusy(true)
    setError('')
    try {
      const result = await apiRequest(`/amendments/${amendmentRecord.id}/decision`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ decision, comments }),
      })
      setAmendmentRecord(result)
      setMessage(`Amendment decision recorded: ${result.review_status}`)
      await refreshAmendments()
    } catch (err) {
      setError(err.message)
    } finally {
      setAmendmentBusy(false)
    }
  }

  async function downloadAmendmentPdf() {
    if (!amendmentRecord) return
    setAmendmentBusy(true)
    setError('')
    try {
      const response = await fetch(
        `${API}/amendments/${amendmentRecord.id}/pdf`,
        { headers: { Authorization: `Bearer ${apiToken}` } }
      )
      if (!response.ok) {
        const data = await response.json().catch(() => ({}))
        throw new Error(data.detail || `PDF download failed (${response.status})`)
      }
      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `${amendmentRecord.contract_id}-amended-copy.pdf`
      document.body.appendChild(link)
      link.click()
      link.remove()
      URL.revokeObjectURL(url)
    } catch (err) {
      setError(err.message)
    } finally {
      setAmendmentBusy(false)
    }
  }

  const activeItem = navigation.find(item => item.label === active)

  return (
    <div className="app-shell">
      {sidebarOpen && (
        <div className="mobile-overlay" onClick={() => setSidebarOpen(false)} />
      )}

      <aside className={`sidebar ${sidebarOpen ? 'sidebar-open' : ''}`}>
        <div className="brand">
          <div className="brand-icon"><ShieldCheck size={25} /></div>
          <div>
            <h2>LEXORA</h2>
            <span>SENTINEL AI</span>
          </div>
          <button className="mobile-close" onClick={() => setSidebarOpen(false)}>
            <X size={20} />
          </button>
        </div>
        
        <nav className="navigation">
          {navigation.map((item, index) => {
            const Icon = item.icon
            const showGroup =
              index === 0 ||
              navigation[index - 1].group !== item.group

            return (
              <div className="nav-group" key={item.label}>
                {showGroup && (
                  <div className="nav-group-label">
                    {item.group}
                  </div>
                )}

                <button
                  className={`nav-item ${active === item.label ? 'active' : ''}`}
                  onClick={() => {
                    setActive(item.label)
                    setSidebarOpen(false)
                    setError('')
                  }}
                >
                  <Icon size={19} />
                  <span>{item.label}</span>
                  {active === item.label && <ChevronRight size={16} />}
                </button>
              </div>
            )
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="security-card">
            <Lock size={18} />
            <div>
              <strong>Secure Workspace</strong>
              <span>Reviewer authentication required</span>
            </div>
          </div>
          <div className="version">LEXORA SENTINEL AI · v1.0</div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button className="menu-button" onClick={() => setSidebarOpen(true)}>
              <Menu size={21} />
            </button>
            <div>
              <div className="breadcrumb">Workspace <span>/</span> {active}</div>
              <h1>{active}</h1>
            </div>
          </div>
          <div className="topbar-right">
            <div className="system-status">
              <span className="status-dot" /> AI SYSTEM
            </div>
            <button className="icon-button" aria-label="Search"><Search size={19} /></button>
            <button className="icon-button" aria-label="Notifications"><Bell size={19} /></button>
            <div className="avatar">LS</div>
          </div>
        </header>

        <div className="page-content">
          {error && <div className="alert error-alert"><AlertTriangle size={18} />{error}</div>}
          {message && <div className="alert success-alert"><CheckCircle2 size={18} />{message}</div>}

          {active === 'Overview' && (
            <>
              
<section className="welcome-section">
  <div className="welcome-content">
    <div className="eyebrow">
      <Sparkles size={15} />
      EVIDENCE-FIRST ENTERPRISE INTELLIGENCE
    </div>

    <h2>
      Intelligent contract
      <br />
      <span>decisions start here.</span>
    </h2>

    <p>
      Transform complex contracts into structured intelligence.
      Identify potential risks, extract obligations, monitor deadlines
      and keep every important decision under human control.
    </p>

    <div className="welcome-status">
      <span className={`status-dot ${review ? 'review-active' : ''}`} />

      <div>
        <strong>
          {review ? 'Review session available' : 'Workspace ready'}
        </strong>

        <span>
          {review
            ? `Workflow: ${review.workflow_status || 'Status not available'}`
            : 'Upload a contract PDF to begin your analysis'}
        </span>
      </div>
    </div>

    <div className="welcome-highlights">
      <span><ShieldCheck size={15} /> Evidence-based</span>
      <span><Activity size={15} /> AI-powered analysis</span>
      <span><Lock size={15} /> Human-controlled</span>
    </div>
  </div>

  <div className="welcome-graphic">
    <div className="welcome-graphic-ring">
      <div className="welcome-graphic-inner">
        <ShieldCheck size={76} strokeWidth={1.2} />
      </div>
    </div>

    <span className="graphic-label">LEXORA SENTINEL AI</span>
    <span className="graphic-subtitle">CONTRACT INTELLIGENCE PLATFORM</span>
  </div>
</section>

              
<section className="metrics-grid">
  {[
    {
      title: 'Contract Reviews',
      value: review ? 1 : 0,
      note: review ? 'Current contract loaded' : 'No contract loaded',
      icon: FileText,
      color: 'blue',
    },
    {
      title: 'High Risk Findings',
      value: review?.deviation_results?.filter(
        item =>
          String(item.risk_assessment?.risk_level || '').toLowerCase() === 'high'
      ).length ?? 0,
      note: review ? 'From current contract analysis' : 'Awaiting analysis',
      icon: AlertTriangle,
      color: 'orange',
    },
    {
      title: 'Total Obligations',
      value: review?.obligations?.length ?? 0,
      note: review ? 'Extracted from current contract' : 'Awaiting analysis',
      icon: ClipboardList,
      color: 'purple',
    },
    {
      title: 'Upcoming Deadlines',
      value: review?.obligations?.filter(item => {
        if (!item.due_date) return false

        const dueDate = new Date(item.due_date)

        if (Number.isNaN(dueDate.getTime())) return false

        const today = new Date()
        today.setHours(0, 0, 0, 0)
        dueDate.setHours(0, 0, 0, 0)

        return dueDate >= today
      }).length ?? 0,
      note: review ? 'Future-dated obligation deadlines' : 'Awaiting analysis',
      icon: Clock,
      color: 'green',
    },
  ].map(metric => {
    const Icon = metric.icon

    return (
      <div className="metric-card" key={metric.title}>
        <div className={`metric-icon ${metric.color}`}>
          <Icon size={21} />
        </div>

        <span className="metric-title">{metric.title}</span>

        <strong className="metric-value">{metric.value}</strong>

        <span className="metric-note">{metric.note}</span>
      </div>
    )
  })}
</section>


              <section className="content-grid">
                <div className="panel upload-panel">
                  <div className="panel-heading">
                    <div><span className="section-kicker">START A NEW REVIEW</span><h3>Analyze a contract</h3></div>
                    <div className="heading-icon"><Upload size={20} /></div>
                  </div>
                  <p className="panel-description">Upload a contract PDF to begin evidence-based contract analysis.</p>

                  <form onSubmit={startAnalysis}>
                    <label className="field-label">Matter ID</label>
                    <input value={matterId} onChange={e => setMatterId(e.target.value)} placeholder="e.g. MATTER-2026-001" />

                    <label className="field-label">Contract ID</label>
                    <input value={contractId} onChange={e => setContractId(e.target.value)} placeholder="e.g. CONTRACT-001" />

                    <label className="field-label">Reviewer API Token</label>
                    <div className="token-input">
                      <input
                        type={showToken ? 'text' : 'password'}
                        value={apiToken}
                        onChange={e => setApiToken(e.target.value)}
                        placeholder="Enter your Bearer token"
                        autoComplete="off"
                      />
                      <button type="button" onClick={() => setShowToken(!showToken)}>
                        {showToken ? 'Hide' : 'Show'}
                      </button>
                    </div>

                    <label className="field-label">Contract PDF</label>
                    <label className="file-drop">
                      <input type="file" accept=".pdf,application/pdf" onChange={e => setFile(e.target.files?.[0] || null)} />
                      <Upload size={26} />
                      <strong>{file ? file.name : 'Click to upload or browse'}</strong>
                      <span>{file ? `${(file.size / 1024 / 1024).toFixed(2)} MB` : 'PDF files · Maximum 10 MB'}</span>
                    </label>
                    <button className="primary-button" type="submit" disabled={loading}>
                      {loading ? 'Processing...' : 'Start Contract Analysis'} <ArrowUpRight size={18} />
                    </button>
                  </form>
                  <p className="muted-note">Your PDF is sent securely to the configured review API for processing.</p>
                </div>

                <div className="right-column">
                  <div className="panel intelligence-panel">
                    <div className="panel-heading">
                      <div><span className="section-kicker">PLATFORM CAPABILITIES</span><h3>Intelligence modules</h3></div>
                      <Activity size={21} className="muted-icon" />
                    </div>
                    {[
                      ['Risk Intelligence', 'Identify contractual risks and deviations', AlertTriangle],
                      ['Obligation Lifecycle', 'Monitor pending and completed duties', ClipboardList],
                      ['Deadline Intelligence', 'Track deadlines and notice windows', Clock],
                      ['Human Review', 'Keep decisions accountable and auditable', Scale],
                    ].map(([name, desc, Icon]) => (
                      <button className="module-row" key={name} onClick={() => setActive(name === 'Obligation Lifecycle' ? 'Obligation Management' : name)}>
                        <div className="module-icon"><Icon size={18} /></div>
                        <div><strong>{name}</strong><span>{desc}</span></div>
                        <ChevronRight size={17} />
                      </button>
                    ))}
                  </div>

                  <div className="panel thread-panel">
                    <span className="section-kicker">EXISTING REVIEW</span>
                    <h3>Retrieve a review</h3>
                    <p className="panel-description">Continue an existing contract review using its thread ID.</p>
                    <input value={threadId} onChange={e => setThreadId(e.target.value)} placeholder="Enter review thread ID" />
                    <button className="secondary-button" onClick={loadReview} disabled={loading}>
                      Load Review <ArrowUpRight size={17} />
                    </button>
                  </div>
                </div>
              </section>
            </>
          )}
          {/* Reports Workspace */}
        {active === 'Reports' && (
          <section className="workspace-page">
            <div className="workspace-page-header">
              <div>
                <span className="section-kicker">DOCUMENT CENTER</span>
                <h2>Review Reports</h2>
                <p>
                  Access backend-generated contract review reports and
                  their recorded human decisions.
                </p>
              </div>
              <div className="heading-icon">
                <FileText size={24} />
              </div>
            </div>

            {review?.final_report &&
            Object.keys(review.final_report).length > 0 ? (
              <>
                <div className="report-availability-card">
                  <CheckCircle2 size={22} />
                  <div>
                    <strong>Final review report available</strong>
                    <p>
                      Matter: {review.final_report.matter_id || 'Not available'}
                      {' · '}
                      Contract: {review.final_report.contract_id || 'Not available'}
                    </p>
                  </div>
                </div>

                <FinalReport report={review.final_report} />
              </>
            ) : (
              <div className="workspace-empty-state">
                <FileSearch size={38} />
                <h3>No final report available</h3>
                <p>
                  Load a review that has an existing backend-generated
                  final report to access it here.
                </p>
                <button
                  className="primary-button"
                  onClick={() => setActive('Overview')}
                >
                  Go to Contract Workspace
                  <ArrowUpRight size={17} />
                </button>
              </div>
            )}
          </section>
        )}

        {/* Settings Workspace */}
        {active === 'Settings' && (
          <section className="workspace-page">
            <div className="workspace-page-header">
              <div>
                <span className="section-kicker">SYSTEM CONFIGURATION</span>
                <h2>Workspace Settings</h2>
                <p>
                  View your current application and reviewer connection
                  configuration.
                </p>
              </div>
              <div className="heading-icon">
                <Settings size={24} />
              </div>
            </div>

            <div className="settings-grid">
              <article className="settings-card">
                <div className="settings-card-icon">
                  <ShieldCheck size={21} />
                </div>
                <div>
                  <span>APPLICATION</span>
                  <h3>Lexora Sentinel AI</h3>
                  <p>Evidence-first contract intelligence platform</p>
                </div>
                <span className="settings-status">ACTIVE</span>
              </article>

              <article className="settings-card">
                <div className="settings-card-icon">
                  <Activity size={21} />
                </div>
                <div>
                  <span>BACKEND API</span>
                  <h3>API Configuration</h3>
                  <p className="settings-value">{API}</p>
                </div>
                <span className="settings-status">CONFIGURED</span>
              </article>

              <article className="settings-card">
                <div className="settings-card-icon">
                  <Lock size={21} />
                </div>
                <div>
                  <span>REVIEWER AUTHENTICATION</span>
                  <h3>
                    {apiToken.trim()
                      ? 'Reviewer token provided'
                      : 'Reviewer token required'}
                  </h3>
                  <p>
                    {apiToken.trim()
                      ? 'A token is available in this browser session.'
                      : 'Enter your reviewer token in the contract workspace.'}
                  </p>
                </div>
                <span className={
                  apiToken.trim() ? 'settings-status' : 'settings-warning'
                }>
                  {apiToken.trim() ? 'PROVIDED' : 'NOT PROVIDED'}
                </span>
              </article>

              <article className="settings-card">
                <div className="settings-card-icon">
                  <FileSearch size={21} />
                </div>
                <div>
                  <span>ACTIVE REVIEW</span>
                  <h3>
                    {threadId.trim() ? 'Review session loaded' : 'No active review'}
                  </h3>
                  <p>
                    {threadId.trim()
                      ? `Thread ID: ${threadId}`
                      : 'Upload a contract or load an existing review.'}
                  </p>
                </div>
                <span className="settings-status">
                  {threadId.trim() ? 'AVAILABLE' : 'IDLE'}
                </span>
              </article>
            </div>

            <div className="settings-security-note">
              <Lock size={20} />
              <div>
                <strong>Security and approval safeguards</strong>
                <p>
                  Authentication is enforced by the backend. Human approval
                  remains mandatory for final report generation. This settings
                  page does not change reviewer permissions or backend rules.
                </p>
              </div>
            </div>
          </section>
        )}


          

{active === 'Clause Amendments' && (
  <div className="page-content amendment-workspace">
    <section className="amendment-hero">
      <div>
        <span className="section-kicker">CONTRACT CHANGE MANAGEMENT</span>
        <h2>Additional Confidentiality Clause</h2>
        <p>Create a manual clause or draft one with Gemini using approved playbook evidence. Every amendment stays a draft until a reviewer approves it.</p>
      </div>
      <ShieldCheck size={34} />
    </section>

    {(error || message) && (
      <div className={error ? 'alert error-alert' : 'alert success-alert'}>
        {error || message}
      </div>
    )}

    <section className="panel amendment-panel">
      <div className="panel-heading">
        <div>
          <span className="section-kicker">SOURCE CONTRACT</span>
          <h3>Contract reference</h3>
        </div>
        <FileText size={22} />
      </div>
      <div className="amendment-form-grid">
        <label>
          Matter ID
          <input value={amendmentMatter || ''} onChange={e => setMatterId(e.target.value)} placeholder="e.g. MAT-001" />
        </label>
        <label>
          Contract ID
          <input value={amendmentContract || ''} onChange={e => setContractId(e.target.value)} placeholder="e.g. C-001" />
        </label>
      </div>
      <p className="muted-note">
        {review?.contract_text
          ? 'Contract text was loaded from the authenticated review thread.'
          : 'No contract text is loaded. Paste the extracted source text below for PDF export.'}
      </p>
      {!review?.contract_text && (
        <textarea className="amendment-textarea" rows={4} value={amendmentContractText} onChange={e => setAmendmentContractText(e.target.value)} placeholder="Paste the original contract text (not the playbook)..."/>
      )}
      <label className="amendment-label">Existing confidentiality clause (optional, used for comparison)</label>
      <textarea className="amendment-textarea" rows={4} value={amendmentOriginalClause} onChange={e => setAmendmentOriginalClause(e.target.value)} placeholder="Paste the existing confidentiality clause or leave blank to use extracted confidentiality clauses from the loaded review."/>
    </section>

    <section className="panel amendment-panel">
      <div className="panel-heading">
        <div>
          <span className="section-kicker">CLAUSE CREATION</span>
          <h3>Choose how to add the clause</h3>
        </div>
        <Sparkles size={22} />
      </div>
      <div className="amendment-methods">
        <button className={amendmentMethod === 'manual' ? 'amendment-method active' : 'amendment-method'} onClick={() => setAmendmentMethod('manual')}>
          <FileText size={20} /><strong>Manual clause</strong><span>Write the wording yourself</span>
        </button>
        <button className={amendmentMethod === 'ai' ? 'amendment-method active' : 'amendment-method'} onClick={() => setAmendmentMethod('ai')}>
          <Sparkles size={20} /><strong>AI-assisted draft</strong><span>Gemini plus approved playbook evidence</span>
        </button>
      </div>

      {amendmentMethod === 'manual' ? (
        <>
          <label className="amendment-label">Proposed confidentiality clause</label>
          <textarea className="amendment-textarea" rows={7} value={amendmentDraft} onChange={e => setAmendmentDraft(e.target.value)} placeholder="Write the additional confidentiality clause here..."/>
        </>
      ) : (
        <>
          <label className="amendment-label">What should the clause protect?</label>
          <textarea className="amendment-textarea" rows={3} value={amendmentPurpose} onChange={e => setAmendmentPurpose(e.target.value)} placeholder="Describe the protection you need..."/>
          <label className="amendment-label">Requested confidentiality duration</label>
          <input value={amendmentDuration} onChange={e => setAmendmentDuration(e.target.value)} placeholder="e.g. 3 years after termination"/>
          <p className="muted-note">AI drafting requires approved playbook evidence in the configured Chroma collection. If no evidence is found, the API returns INSUFFICIENT EVIDENCE rather than creating an unsupported AI draft.</p>
        </>
      )}
      <button className="primary-button amendment-action" onClick={createAmendment} disabled={amendmentBusy}>
        {amendmentBusy ? 'Working...' : amendmentMethod === 'manual' ? 'Save manual draft' : 'Generate AI draft'}
      </button>
    </section>

    {amendmentRecord && (
      <section className="panel amendment-panel">
        <div className="panel-heading">
          <div>
            <span className="section-kicker">AMENDMENT #{amendmentRecord.id}</span>
            <h3>Review proposed wording</h3>
          </div>
          <span className="amendment-status">{amendmentRecord.review_status}</span>
        </div>
        <label className="amendment-label">Proposed clause (editable before submission)</label>
        <textarea className="amendment-textarea" rows={8} value={amendmentDraft} onChange={e => setAmendmentDraft(e.target.value)} />
        {amendmentRecord.evidence_status && <p className="muted-note">Evidence status: {amendmentRecord.evidence_status}</p>}
        {(amendmentRecord.validation_notes || []).map((note, index) => (
          <p className="amendment-warning" key={index}><AlertTriangle size={15}/>{note}</p>
        ))}
        {(amendmentRecord.evidence_references || []).length > 0 && (
          <div className="amendment-evidence">
            <strong>Approved playbook references</strong>
            {amendmentRecord.evidence_references.map((ref, index) => (
              <p key={index}>{ref.document_name || ref.document_id} · Page {ref.page_number ?? 'N/A'} · {ref.chunk_id || ''}</p>
            ))}
          </div>
        )}
        {amendmentRecord.reviewer_comments && <p className="muted-note">Reviewer comments: {amendmentRecord.reviewer_comments}</p>}
        {['DRAFT', 'CHANGES_REQUESTED'].includes(amendmentRecord.review_status) && (
          <div className="amendment-buttons">
            <button className="secondary-button" onClick={saveAmendmentEdit} disabled={amendmentBusy}>Save changes</button>
            <button className="primary-button" onClick={submitAmendmentForReview} disabled={amendmentBusy}>Submit for review</button>
          </div>
        )}
        {amendmentRecord.review_status === 'PENDING_REVIEW' && (
          <div className="amendment-buttons">
            <button className="approve-button" onClick={() => decideAmendment('APPROVED')} disabled={amendmentBusy}>Approve amendment</button>
            <button className="reject-button" onClick={() => decideAmendment('REJECTED')} disabled={amendmentBusy}>Reject</button>
            <button className="changes-button" onClick={() => decideAmendment('CHANGES_REQUESTED')} disabled={amendmentBusy}>Request changes</button>
          </div>
        )}
        {amendmentRecord.review_status === 'APPROVED' && (
          <button className="primary-button amendment-action" onClick={downloadAmendmentPdf} disabled={amendmentBusy}>Download approved amended copy (PDF)</button>
        )}
      </section>
    )}

    <section className="panel amendment-panel">
      <div className="panel-heading">
        <div>
          <span className="section-kicker">SAVED RECORDS</span>
          <h3>Amendments for this contract</h3>
        </div>
        <button className="secondary-button" onClick={refreshAmendments} disabled={amendmentBusy}>Refresh</button>
      </div>
      {amendmentList.length ? amendmentList.map(item => (
        <button className="amendment-list-row" key={item.id} onClick={() => {setAmendmentRecord(item); setAmendmentDraft(item.proposed_clause || '')}}>
          <span><strong>#{item.id} · {item.creation_method}</strong><small>{item.clause_type} · {item.created_at ? new Date(item.created_at).toLocaleString() : ''}</small></span>
          <span className="amendment-status">{item.review_status}</span>
        </button>
      )) : <p className="muted-note">No saved amendments loaded. Select Refresh to retrieve records for the current matter and contract.</p>}
    </section>
    <p className="amendment-disclaimer">Drafting assistance only. This feature does not determine legal validity. The generated PDF is a text-based amended copy of extracted contract text plus the approved clause; it does not preserve the original PDF layout or signatures.</p>
  </div>
)}

{!['Overview', 'Reports', 'Settings', 'Clause Amendments'].includes(active) && (
  <section className="panel section-panel">

    <div className="section-panel-icon">
      {activeItem && <activeItem.icon size={28} />}
    </div>

    <span className="section-kicker">LEXORA SENTINEL AI</span>
    <h2>{active}</h2>

    {!review ? (
  <div className="review-empty-state">

    <div className="review-empty-content">
      <span className="section-kicker">
        {active === 'Contract Analysis' && 'CONTRACT INTELLIGENCE'}
        {active === 'Risk Intelligence' && 'RISK GOVERNANCE'}
        {active === 'Obligation Management' && 'OBLIGATION TRACKING'}
        {active === 'Deadline Intelligence' && 'DEADLINE MONITORING'}
        {active === 'Human Review' && 'HUMAN OVERSIGHT'}
      </span>

      <h3>
        {active === 'Contract Analysis' && 'Contract analysis awaits a review'}
        {active === 'Risk Intelligence' && 'Understand your contract risks'}
        {active === 'Obligation Management' && 'Track contractual obligations'}
        {active === 'Deadline Intelligence' && 'Monitor important deadlines'}
        {active === 'Human Review' && 'Review decisions with confidence'}
      </h3>

      <p>
        {active === 'Contract Analysis' &&
          'Extracted clauses and AI analysis will appear here after loading a contract review.'}

        {active === 'Risk Intelligence' &&
          'Risk findings, assessment status and supporting evidence will appear here.'}

        {active === 'Obligation Management' &&
          'Contractual duties, responsible parties and lifecycle progress will appear here.'}

        {active === 'Deadline Intelligence' &&
          'Upcoming deadlines, overdue obligations and renewal information will appear here.'}

        {active === 'Human Review' &&
          'Review validation results, examine evidence and submit authorized decisions here.'}
      </p>
    </div>

    <div className="review-empty-loader">
      <label className="field-label">Retrieve Existing Review</label>

      <input
        value={threadId}
        onChange={e => setThreadId(e.target.value)}
        placeholder="Enter review thread ID"
      />

      <button
        className="primary-button"
        onClick={loadReview}
        disabled={loading}
      >
        {loading ? 'Loading...' : 'Load Review'}
      </button>
    </div>

  </div>
) : (
      <>
        {/* Contract information */}
        <div className="review-results">
          <h3>Contract Information</h3>

          <p>
            <strong>Contract ID:</strong>{' '}
            {review.contract_id || 'Not available'}
          </p>

          <p>
            <strong>Workflow:</strong>{' '}
            {review.workflow_status || 'Not available'}
          </p>

          <p>
            <strong>Validation:</strong>{' '}
            {review.validation_status || 'Not available'}
          </p>

          <p>
            <strong>Thread ID:</strong>{' '}
            {review.thread_id || threadId}
          </p>

          <p>
            <strong>Human Decision:</strong>{' '}
            {review.human_decision || 'Pending'}
          </p>
        </div>

        {/* Contract Analysis */}
        
{active === 'Contract Analysis' && (
  <div className="analysis-workspace">
    <section className="analysis-hero">
      <div>
        <span className="section-kicker">CONTRACT INTELLIGENCE ENGINE</span>
        <h2>Contract Analysis</h2>
        <p>
          Review extracted contract clauses, AI-generated interpretations
          and identified contractual obligations using backend analysis data.
        </p>
      </div>

      <div className="analysis-hero-icon">
        <FileSearch size={34} />
      </div>
    </section>

    <section className="analysis-stats">
      <article className="analysis-stat-card">
        <div className="analysis-stat-icon blue">
          <FileText size={20} />
        </div>
        <span>Extracted Clauses</span>
        <strong>{review.clauses?.length ?? 0}</strong>
        <small>Records returned by backend</small>
      </article>

      <article className="analysis-stat-card">
        <div className="analysis-stat-icon purple">
          <Sparkles size={20} />
        </div>
        <span>AI Analysis Records</span>
        <strong>{review.llm_analysis?.length ?? 0}</strong>
        <small>AI analysis records returned</small>
      </article>

      <article className="analysis-stat-card">
        <div className="analysis-stat-icon green">
          <ClipboardList size={20} />
        </div>
        <span>Extracted Obligations</span>
        <strong>{review.obligations?.length ?? 0}</strong>
        <small>Contract duties identified</small>
      </article>
    </section>

    <section className="analysis-status-panel">
      <div className="analysis-status-heading">
        <div>
          <span className="section-kicker">PROCESSING INFORMATION</span>
          <h3>Analysis pipeline status</h3>
        </div>

        <Activity size={22} />
      </div>

      <div className="analysis-status-content">
        <div>
          <span>Gemini Analysis Status</span>
          <strong>{review.llm_analysis_status || 'Not available'}</strong>
        </div>

        <div>
          <span>Contract ID</span>
          <strong>{review.contract_id || 'Not available'}</strong>
        </div>

        <div>
          <span>Workflow Status</span>
          <strong>{review.workflow_status || 'Not available'}</strong>
        </div>
      </div>

      <p className="analysis-disclaimer">
        These values reflect the current backend response. Missing or
        unavailable analysis records are not treated as successful results.
      </p>
    </section>

    <section className="analysis-results-section">
      <div className="analysis-section-heading">
        <div>
          <span className="section-kicker">SOURCE DOCUMENT INTELLIGENCE</span>
          <h3>Extracted Contract Clauses</h3>
          <p>Original contract text and clause classification.</p>
        </div>
        <FileText size={22} />
      </div>

      <ResultList
        title="Extracted Contract Clauses"
        items={review.clauses}
      />
    </section>

    <section className="analysis-results-section">
      <div className="analysis-section-heading">
        <div>
          <span className="section-kicker">ARTIFICIAL INTELLIGENCE</span>
          <h3>AI Clause Analysis</h3>
          <p>Classification, responsible parties and AI explanations.</p>
        </div>
        <Sparkles size={22} />
      </div>

      <ResultList
        title="Gemini Clause Analysis"
        items={review.llm_analysis}
      />
    </section>
  </div>
)}


        

        
{/* Risk Intelligence */}
{active === 'Risk Intelligence' && (
  <div className="risk-workspace">

    <section className="risk-hero">
      <div>
        <span className="section-kicker">
          CONTRACT RISK GOVERNANCE
        </span>
        <h2>Risk Intelligence</h2>
        <p>
          Identify contractual deviations, examine policy-based risk
          assessments and review evidence before making decisions.
        </p>
      </div>

      <div className="risk-hero-icon">
        <AlertTriangle size={34} />
      </div>
    </section>

    <section className="risk-metrics-grid">

      <article className="risk-metric-card">
        <div className="risk-metric-icon blue">
          <FileSearch size={20} />
        </div>
        <span>Total Findings</span>
        <strong>
          {review.risk_summary?.total_findings ??
            review.deviation_results?.length ?? 0}
        </strong>
        <small>Findings returned by backend</small>
      </article>

      <article className="risk-metric-card">
        <div className="risk-metric-icon green">
          <CheckCircle2 size={20} />
        </div>
        <span>Assessed Findings</span>
        <strong>
          {review.risk_summary?.assessed_findings ?? 0}
        </strong>
        <small>Completed risk assessments</small>
      </article>

      <article className="risk-metric-card">
        <div className="risk-metric-icon orange">
          <Activity size={20} />
        </div>
        <span>Unassessed Findings</span>
        <strong>
          {review.risk_summary?.unassessed_findings ?? 0}
        </strong>
        <small>Require further assessment</small>
      </article>

      <article className="risk-metric-card">
        <div className="risk-metric-icon red">
          <ShieldCheck size={20} />
        </div>
        <span>Human Review Required</span>
        <strong>
          {review.risk_summary?.findings_requiring_human_review ?? 0}
        </strong>
        <small>Flagged for reviewer attention</small>
      </article>

    </section>

    <section className="risk-overview-panel">

      <div className="risk-panel-heading">
        <div>
          <span className="section-kicker">
            ASSESSMENT OVERVIEW
          </span>
          <h3>Risk Assessment Status</h3>
        </div>

        <Activity size={22} />
      </div>

      <div className="risk-status-grid">
        <div>
          <span>Overall Status</span>
          <strong>
            {review.risk_summary?.overall_status || 'Not available'}
          </strong>
        </div>

        <div>
          <span>Assessment Uncertainty</span>
          <strong>
            {String(review.risk_summary?.uncertainty ?? 'Not available')}
          </strong>
        </div>

        <div>
          <span>Findings Returned</span>
          <strong>
            {review.deviation_results?.length ?? 0}
          </strong>
        </div>
      </div>

      <p className="risk-disclaimer">
        Risk figures reflect the current backend response.
        Unassessed findings must not be interpreted as low-risk
        or cleared findings.
      </p>

    </section>

    <section className="risk-distribution-panel">

      <div className="risk-panel-heading">
        <div>
          <span className="section-kicker">
            RISK CLASSIFICATION
          </span>
          <h3>Risk Level Distribution</h3>
        </div>

        <AlertTriangle size={22} />
      </div>

      {Object.entries(
        review.risk_summary?.risk_level_counts || {}
      ).length > 0 ? (
        <div className="risk-distribution-list">

          {Object.entries(
            review.risk_summary?.risk_level_counts || {}
          ).map(([level, count]) => {
            const counts = Object.values(
              review.risk_summary?.risk_level_counts || {}
            ).map(value => Number(value) || 0)

            const maximum = Math.max(1, ...counts)
            const percentage = Math.max(
              0,
              Math.min(100, ((Number(count) || 0) / maximum) * 100)
            )

            return (
              <div className="risk-distribution-row" key={level}>
                <div className="risk-distribution-label">
                  <strong>{level.replaceAll('_', ' ')}</strong>
                  <span>{count}</span>
                </div>

                <div className="risk-progress-track">
                  <div
                    className={`risk-progress-fill ${String(level).toLowerCase()}`}
                    style={{ width: `${percentage}%` }}
                  />
                </div>
              </div>
            )
          })}

        </div>
      ) : (
        <p className="muted-note">
          No risk-level distribution returned by the backend.
        </p>
      )}

      <p className="risk-disclaimer">
        Bars show relative counts within the returned risk categories,
        not an absolute risk probability.
      </p>

    </section>

    <section className="risk-findings-panel">

      <div className="risk-panel-heading">
        <div>
          <span className="section-kicker">
            EVIDENCE-BASED REVIEW
          </span>
          <h3>Contract Risk Findings</h3>
          <p>
            Examine contract evidence, risk scores, approved playbook
            evidence, rule comparisons and reviewer recommendations.
          </p>
        </div>

        <FileText size={22} />
      </div>

      <ResultList
        title="Contract Risk Findings"
        items={review.deviation_results}
      />

    </section>

  </div>
)}


        
{/* Obligation Management */}
{active === 'Obligation Management' && (
  <div className="obligation-workspace">

    <section className="obligation-hero">
      <div>
        <span className="section-kicker">
          CONTRACTUAL RESPONSIBILITY MANAGEMENT
        </span>
        <h2>Obligation Management</h2>
        <p>
          Track extracted contractual duties, responsible parties,
          lifecycle progress, renewal conditions and obligations
          that require human attention.
        </p>
      </div>

      <div className="obligation-hero-icon">
        <ClipboardList size={34} />
      </div>
    </section>

    <section className="obligation-metrics-grid">

      <article className="obligation-metric-card">
        <div className="obligation-metric-icon blue">
          <ClipboardList size={20} />
        </div>
        <span>Total Obligations</span>
        <strong>
          {review.obligation_summary?.total_obligations ??
            review.obligations?.length ?? 0}
        </strong>
        <small>Extracted contractual duties</small>
      </article>

      <article className="obligation-metric-card">
        <div className="obligation-metric-icon orange">
          <Clock size={20} />
        </div>
        <span>Pending</span>
        <strong>
          {review.obligation_summary?.pending ?? 0}
        </strong>
        <small>Awaiting completion</small>
      </article>

      <article className="obligation-metric-card">
        <div className="obligation-metric-icon purple">
          <Activity size={20} />
        </div>
        <span>In Progress</span>
        <strong>
          {review.obligation_summary?.in_progress ?? 0}
        </strong>
        <small>Currently being tracked</small>
      </article>

      <article className="obligation-metric-card">
        <div className="obligation-metric-icon green">
          <CheckCircle2 size={20} />
        </div>
        <span>Completed</span>
        <strong>
          {review.obligation_summary?.completed ?? 0}
        </strong>
        <small>Marked as completed by workflow</small>
      </article>

    </section>

    <section className="obligation-progress-panel">

      <div className="obligation-panel-heading">
        <div>
          <span className="section-kicker">
            LIFECYCLE MONITORING
          </span>
          <h3>Obligation Completion Progress</h3>
        </div>
        <Activity size={22} />
      </div>

      <div className="obligation-progress-value">
        <strong>
          {Number(
            review.obligation_summary?.completion_percentage ?? 0
          ) || 0}%
        </strong>
        <span>Reported completion</span>
      </div>

      <div
        className="obligation-progress-track"
        role="progressbar"
        aria-label="Obligation completion"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.max(
          0,
          Math.min(
            100,
            Number(review.obligation_summary?.completion_percentage) || 0
          )
        )}
      >
        <div
          className="obligation-progress-fill"
          style={{
            width: `${Math.max(
              0,
              Math.min(
                100,
                Number(review.obligation_summary?.completion_percentage) || 0
              )
            )}%`
          }}
        />
      </div>

      <div className="obligation-progress-footer">
        <span>
          {review.obligation_summary?.completed ?? 0} completed
        </span>
        <span>
          {review.obligation_summary?.total_obligations ?? 0} total
        </span>
      </div>

      <p className="obligation-disclaimer">
        Completion percentage reflects the value reported by the backend.
        It is not independently recalculated by the frontend.
      </p>

    </section>

    <section className="obligation-attention-grid">

      <article className="obligation-attention-card overdue">
        <div>
          <span>Overdue Obligations</span>
          <strong>
            {review.obligation_summary?.overdue ?? 0}
          </strong>
        </div>
        <AlertTriangle size={25} />
      </article>

      <article className="obligation-attention-card review">
        <div>
          <span>Needs Review</span>
          <strong>
            {review.obligation_summary?.needs_review ?? 0}
          </strong>
        </div>
        <ShieldCheck size={25} />
      </article>

      <article className="obligation-attention-card governance">
        <div>
          <span>Human Review Required</span>
          <strong>
            {String(
              review.obligation_summary?.requires_human_review ??
                'Not available'
            )}
          </strong>
        </div>
        <Lock size={25} />
      </article>

    </section>

    <section className="obligation-records-panel">

      <div className="obligation-panel-heading">
        <div>
          <span className="section-kicker">
            EXTRACTED CONTRACTUAL DUTIES
          </span>
          <h3>Obligation Records</h3>
          <p>
            Review descriptions, classifications, responsible parties,
            due dates, lifecycle and renewal intelligence.
          </p>
        </div>

        <FileText size={22} />
      </div>

      <ResultList
        title="Extracted Contract Obligations"
        items={review.obligations}
      />

    </section>

  </div>
)}


        
{/* Deadline Intelligence */}
{active === 'Deadline Intelligence' && (() => {
  const obligations = Array.isArray(review.obligations)
    ? review.obligations
    : []

  const today = new Date()
  today.setHours(0, 0, 0, 0)

  const next30Days = new Date(today)
  next30Days.setDate(next30Days.getDate() + 30)

  const getDueDate = (item) => {
    if (!item.due_date) return null

    const parsed = new Date(item.due_date)

    if (Number.isNaN(parsed.getTime())) return null

    parsed.setHours(0, 0, 0, 0)
    return parsed
  }

  const overdueCount = obligations.filter(item => {
    const date = getDueDate(item)
    return date && date < today
  }).length

  const dueTodayCount = obligations.filter(item => {
    const date = getDueDate(item)
    return date && date.getTime() === today.getTime()
  }).length

  const upcomingCount = obligations.filter(item => {
    const date = getDueDate(item)
    return date && date > today && date <= next30Days
  }).length

  const undatedCount = obligations.filter(item => {
    return !getDueDate(item)
  }).length

  const sortedObligations = [...obligations].sort((a, b) => {
    const dateA = getDueDate(a)
    const dateB = getDueDate(b)

    if (!dateA && !dateB) return 0
    if (!dateA) return 1
    if (!dateB) return -1

    return dateA - dateB
  })

  const getDeadlineStatus = (item) => {
    const date = getDueDate(item)

    if (!date) return 'Date unavailable'
    if (date < today) return 'Overdue'
    if (date.getTime() === today.getTime()) return 'Due today'
    if (date <= next30Days) return 'Upcoming'

    return 'Scheduled'
  }

  const formatDeadlineDate = (item) => {
    const date = getDueDate(item)

    return date
      ? date.toLocaleDateString()
      : 'No valid due date available'
  }

  return (
    <div className="deadline-workspace">

      <section className="deadline-hero">
        <div>
          <span className="section-kicker">
            CONTRACTUAL DEADLINE MONITORING
          </span>
          <h2>Deadline Intelligence</h2>
          <p>
            Monitor contractual due dates, identify overdue obligations,
            examine renewal conditions and review available notice-period
            evidence.
          </p>
        </div>

        <div className="deadline-hero-icon">
          <Clock size={34} />
        </div>
      </section>

      <section className="deadline-metrics-grid">

        <article className="deadline-metric-card">
          <div className="deadline-metric-icon red">
            <AlertTriangle size={20} />
          </div>
          <span>Overdue</span>
          <strong>{overdueCount}</strong>
          <small>Past their extracted due date</small>
        </article>

        <article className="deadline-metric-card">
          <div className="deadline-metric-icon orange">
            <Clock size={20} />
          </div>
          <span>Due Today</span>
          <strong>{dueTodayCount}</strong>
          <small>Due on the current date</small>
        </article>

        <article className="deadline-metric-card">
          <div className="deadline-metric-icon blue">
            <Activity size={20} />
          </div>
          <span>Upcoming · 30 Days</span>
          <strong>{upcomingCount}</strong>
          <small>Due within the next 30 days</small>
        </article>

        <article className="deadline-metric-card">
          <div className="deadline-metric-icon gray">
            <FileSearch size={20} />
          </div>
          <span>Missing / Invalid Dates</span>
          <strong>{undatedCount}</strong>
          <small>Require date verification</small>
        </article>

      </section>

      <section className="deadline-overview-panel">

        <div className="deadline-panel-heading">
          <div>
            <span className="section-kicker">
              DEADLINE WORKFLOW
            </span>
            <h3>Monitoring Overview</h3>
          </div>
          <ShieldCheck size={22} />
        </div>

        <div className="deadline-overview-grid">
          <div>
            <span>Total Obligations</span>
            <strong>{obligations.length}</strong>
          </div>

          <div>
            <span>With Valid Due Dates</span>
            <strong>{obligations.length - undatedCount}</strong>
          </div>

          <div>
            <span>Renewal Information Available</span>
            <strong>
              {obligations.filter(item =>
                item.renewal_intelligence &&
                Object.keys(item.renewal_intelligence).length > 0
              ).length}
            </strong>
          </div>
        </div>

        <p className="deadline-disclaimer">
          Date categories are calculated from extracted due_date values.
          They do not independently establish legal notice periods,
          contractual extensions or actual completion status.
        </p>

      </section>

      <section className="deadline-timeline-panel">

        <div className="deadline-panel-heading">
          <div>
            <span className="section-kicker">
              CHRONOLOGICAL OBLIGATION RECORDS
            </span>
            <h3>Deadline Timeline</h3>
            <p>
              Obligations are ordered by their extracted due dates.
            </p>
          </div>
          <CalendarDays size={22} />
        </div>

        {sortedObligations.length > 0 ? (
          <div className="deadline-timeline-list">

            {sortedObligations.map((item, index) => {
              const status = getDeadlineStatus(item)
              const deadlineRecords = Array.isArray(
                item.deadline_intelligence
              )
                ? item.deadline_intelligence
                : []

              const renewal = item.renewal_intelligence || {}

              return (
                <article
                  className="deadline-record-card"
                  key={item.obligation_id || index}
                >

                  <div className="deadline-record-header">
                    <div>
                      <span className="card-eyebrow">
                        OBLIGATION {index + 1}
                      </span>

                      <h4>
                        {item.obligation_id || `Obligation ${index + 1}`}
                      </h4>
                    </div>

                    <span className={`deadline-status ${status
                      .toLowerCase()
                      .replaceAll(' ', '-')}`}>
                      {status}
                    </span>
                  </div>

                  <div className="deadline-record-description">
                    <span>Obligation Description</span>
                    <p>
                      {item.description || 'Description not available'}
                    </p>
                  </div>

                  <div className="deadline-record-details">

                    <div>
                      <span>Due Date</span>
                      <strong>{formatDeadlineDate(item)}</strong>
                    </div>

                    <div>
                      <span>Responsible Party</span>
                      <strong>
                        {item.responsible_party || 'Not specified'}
                      </strong>
                    </div>

                    <div>
                      <span>Lifecycle Status</span>
                      <strong>
                        {item.lifecycle_intelligence?.status || 'Not available'}
                      </strong>
                    </div>

                    <div>
                      <span>Deadline Records</span>
                      <strong>{deadlineRecords.length}</strong>
                    </div>

                  </div>

                  <div className="deadline-evidence-block">
                    <strong>Deadline Intelligence Evidence</strong>

                    {deadlineRecords.length > 0 ? (
                      deadlineRecords.map((record, recordIndex) => (
                        <pre key={recordIndex}>
                          {formatValue(record)}
                        </pre>
                      ))
                    ) : (
                      <p>No separate deadline intelligence records returned.</p>
                    )}
                  </div>

                  <div className="deadline-evidence-block">
                    <strong>Renewal & Notice Information</strong>

                    <div className="deadline-renewal-grid">
                      <div>
                        <span>Renewal Type</span>
                        <strong>
                          {renewal.renewal_type || 'Not available'}
                        </strong>
                      </div>

                      <div>
                        <span>Initial Term</span>
                        <strong>
                          {renewal.initial_term || 'Not available'}
                        </strong>
                      </div>

                      <div>
                        <span>Renewal Condition</span>
                        <strong>
                          {renewal.renewal_condition || 'Not available'}
                        </strong>
                      </div>

                      <div>
                        <span>Notice Deadline Status</span>
                        <strong>
                          {renewal.notice_deadline_status || 'Not available'}
                        </strong>
                      </div>
                    </div>
                  </div>

                  <div className="deadline-record-footer">
                    <span>
                      Source Clause: {item.source_clause || 'Not available'}
                    </span>
                    <span>
                      Page: {item.page_number ?? 'Not available'}
                    </span>
                  </div>

                </article>
              )
            })}

          </div>
        ) : (
          <p className="muted-note">
            No obligation records were returned by the backend.
            Upload or load a contract review to inspect deadline evidence.
          </p>
        )}

      </section>

      <section className="deadline-source-panel">

        <div className="deadline-panel-heading">
          <div>
            <span className="section-kicker">
              ORIGINAL DOCUMENT EVIDENCE
            </span>
            <h3>Contract Clauses Containing Date Evidence</h3>
            <p>
              Review the extracted clause text associated with contractual
              dates and obligations.
            </p>
          </div>
          <FileText size={22} />
        </div>

        <ResultList
          title="Contract Clauses Containing Date Evidence"
          items={review.clauses}
        />

      </section>

    </div>
  )
})()}

        
{/* Human Review */}
{active === 'Human Review' && (
  <div className="human-review-workspace">

    <section className="human-review-hero">
      <div>
        <span className="section-kicker">
          GOVERNANCE & HUMAN OVERSIGHT
        </span>
        <h2>Human Review Center</h2>
        <p>
          Review contract intelligence, verify supporting evidence
          and record an authorized reviewer decision. Automated
          analysis does not replace human judgment.
        </p>
      </div>

      <div className="human-review-hero-icon">
        <Scale size={36} />
      </div>
    </section>

    <section className="human-review-status-panel">

      <div className="human-review-panel-heading">
        <div>
          <span className="section-kicker">
            REVIEW WORKFLOW
          </span>
          <h3>Current Review Status</h3>
        </div>

        <ShieldCheck size={23} />
      </div>

      <div className="human-review-status-grid">

        <article>
          <span>Workflow Status</span>
          <strong>
            {review.workflow_status || 'Not available'}
          </strong>
        </article>

        <article>
          <span>Validation Status</span>
          <strong>
            {review.validation_status || 'Not available'}
          </strong>
        </article>

        <article>
          <span>Human Decision</span>
          <strong>
            {review.human_decision || 'Awaiting decision'}
          </strong>
        </article>

        <article>
          <span>Review Pending</span>
          <strong>
            {String(review.pending ?? false)}
          </strong>
        </article>

      </div>

      <div className="human-review-decision-banner">
        {review.pending && !review.human_decision ? (
          <>
            <span className="human-review-status-dot pending" />
            <div>
              <strong>Reviewer action is pending</strong>
              <p>
                Examine the contract evidence and workflow information
                before submitting a decision.
              </p>
            </div>
          </>
        ) : review.human_decision ? (
          <>
            <span className="human-review-status-dot completed" />
            <div>
              <strong>Human decision recorded</strong>
              <p>
                Recorded decision: {review.human_decision}.
                Review the details and available final report below.
              </p>
            </div>
          </>
        ) : (
          <>
            <span className="human-review-status-dot neutral" />
            <div>
              <strong>Review status unavailable or not pending</strong>
              <p>
                No decision action is currently available from the
                returned review state.
              </p>
            </div>
          </>
        )}
      </div>

    </section>

    <section className="human-review-details-grid">

      <article className="human-review-detail-card">
        <div className="human-review-detail-icon">
          <Lock size={20} />
        </div>
        <span>Reviewer Identity</span>
        <strong>
          {review.reviewer_id || review.reviewer || 'Not assigned'}
        </strong>
        <small>Identity information returned by backend</small>
      </article>

      <article className="human-review-detail-card">
        <div className="human-review-detail-icon">
          <FileText size={20} />
        </div>
        <span>Contract Reference</span>
        <strong>
          {review.contract_id || 'Not available'}
        </strong>
        <small>Current contract under review</small>
      </article>

      <article className="human-review-detail-card">
        <div className="human-review-detail-icon">
          <Activity size={20} />
        </div>
        <span>Review Thread</span>
        <strong>
          {review.thread_id || threadId || 'Not available'}
        </strong>
        <small>Current review workflow identifier</small>
      </article>

    </section>

    <section className="human-review-comments-panel">

      <div className="human-review-panel-heading">
        <div>
          <span className="section-kicker">
            REVIEWER FEEDBACK
          </span>
          <h3>Recorded Reviewer Comments</h3>
        </div>
        <FileText size={22} />
      </div>

      <div className="human-review-comment-content">
        {review.reviewer_comments ? (
          <p>{review.reviewer_comments}</p>
        ) : (
          <p className="muted-note">
            No reviewer comments were returned by the backend.
          </p>
        )}
      </div>

    </section>

    {review.pending && !review.human_decision && (
      <section className="human-review-decision-panel">

        <div className="human-review-panel-heading">
          <div>
            <span className="section-kicker">
              AUTHORIZED REVIEWER ACTION
            </span>
            <h3>Submit Review Decision</h3>
            <p>
              Choose the appropriate decision after examining the
              contract findings and supporting evidence.
            </p>
          </div>
          <Scale size={23} />
        </div>

        <div className="human-review-warning">
          <AlertTriangle size={20} />
          <p>
            Approval, rejection and change requests are recorded
            through the existing backend workflow. Rejection and
            change requests require reviewer comments.
          </p>
        </div>

        <div className="human-review-decision-actions">

          <button
            type="button"
            className="human-review-action approve"
            onClick={() => submitDecision('APPROVED')}
            disabled={loading}
          >
            <CheckCircle2 size={19} />
            <span>
              <strong>Approve Contract</strong>
              <small>Record an approval decision</small>
            </span>
          </button>

          <button
            type="button"
            className="human-review-action reject"
            onClick={() => submitDecision('REJECTED')}
            disabled={loading}
          >
            <AlertTriangle size={19} />
            <span>
              <strong>Reject Contract</strong>
              <small>Comments are required</small>
            </span>
          </button>

          <button
            type="button"
            className="human-review-action changes"
            onClick={() => submitDecision('CHANGES_REQUESTED')}
            disabled={loading}
          >
            <FileText size={19} />
            <span>
              <strong>Request Changes</strong>
              <small>Comments are required</small>
            </span>
          </button>

        </div>

        {loading && (
          <p className="human-review-loading">
            Processing reviewer action...
          </p>
        )}

      </section>
    )}

        {review.final_report &&
      Object.keys(review.final_report).length > 0 && (
        <section className="human-review-report-section">
          <div className="human-review-panel-heading">
            <div>
              <span className="section-kicker">
                REVIEW OUTPUT
              </span>
              <h3>Final Contract Review Report</h3>
            </div>
            <FileText size={22} />
          </div>

          <FinalReport report={review.final_report} />
        </section>
      )}

    </div>
  )
  }

    </>

    )}
  </section>
)}

        </div>
      </main>
    </div>
  )
}

export default App