
import { useState } from 'react'
import {
  ShieldCheck, LayoutDashboard, FileText, AlertTriangle,
  ClipboardList, Clock, Settings, Search, Bell, Upload,
  ChevronRight, Menu, X, Sparkles, Activity, Scale,
  CheckCircle2, Lock, ArrowUpRight, FileSearch
} from 'lucide-react'
import './App.css'

const navigation = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'Contract Analysis', icon: FileSearch },
  { label: 'Risk Intelligence', icon: AlertTriangle },
  { label: 'Obligation Management', icon: ClipboardList },
  { label: 'Deadline Intelligence', icon: Clock },
  { label: 'Human Review', icon: Scale },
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

        <div className="workspace-label">WORKSPACE</div>
        <nav className="navigation">
          {navigation.map(item => {
            const Icon = item.icon
            return (
              <button
                key={item.label}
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
          <button className="nav-item settings-item" onClick={() => setActive('Settings')}>
            <Settings size={19} /><span>Settings</span>
          </button>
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
                <div>
                  <div className="eyebrow"><Sparkles size={15} /> EVIDENCE-FIRST ENTERPRISE INTELLIGENCE</div>
                  <h2>Contract intelligence,<br /><span>with confidence.</span></h2>
                  <p>Analyze contracts, identify risks, track obligations and support accountable human decisions.</p>
                </div>
                <div className="welcome-graphic"><ShieldCheck size={100} strokeWidth={1} /></div>
              </section>

              <section className="metrics-grid">
                {[
                  { title: 'Contract Reviews', value: '—', note: 'Live backend data pending', icon: FileText, color: 'blue' },
                  { title: 'High Risk Findings', value: '—', note: 'Awaiting analysis', icon: AlertTriangle, color: 'orange' },
                  { title: 'Total Obligations', value: '—', note: 'Awaiting analysis', icon: ClipboardList, color: 'purple' },
                  { title: 'Upcoming Deadlines', value: '—', note: 'Awaiting analysis', icon: Clock, color: 'green' },
                ].map(metric => {
                  const Icon = metric.icon
                  return (
                    <div className="metric-card" key={metric.title}>
                      <div className={`metric-icon ${metric.color}`}><Icon size={21} /></div>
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

          
{active !== 'Overview' && (
  <section className="panel section-panel">

    <div className="section-panel-icon">
      {activeItem && <activeItem.icon size={28} />}
    </div>

    <span className="section-kicker">LEXORA SENTINEL AI</span>
    <h2>{active}</h2>

    {!review ? (
      <div>
        <p>
          Upload a contract or retrieve an existing review to display
          verified intelligence from your backend.
        </p>

        <label className="field-label">Review Thread ID</label>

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
          <>
            <div className="review-results">
              <h3>Analysis Overview</h3>

              <p>
                <strong>Clauses:</strong>{' '}
                {review.clauses?.length ?? 0}
              </p>

              <p>
                <strong>Gemini Analysis:</strong>{' '}
                {review.llm_analysis_status || 'Not available'}
              </p>

              <p>
                <strong>Obligations:</strong>{' '}
                {review.obligations?.length ?? 0}
              </p>
            </div>

            <ResultList
              title="Extracted Contract Clauses"
              items={review.clauses}
            />

            <ResultList
              title="Gemini Clause Analysis"
              items={review.llm_analysis}
            />
          </>
        )}

        {/* Risk Intelligence */}
        {active === 'Risk Intelligence' && (
          <>
            <div className="review-results">
              <h3>Risk Intelligence Summary</h3>

              <h2>
                {review.risk_summary?.total_findings ?? 0}
                {' '}Total Findings
              </h2>

              <p>
                <strong>Assessed Findings:</strong>{' '}
                {review.risk_summary?.assessed_findings ?? 0}
              </p>

              <p>
                <strong>Unassessed Findings:</strong>{' '}
                {review.risk_summary?.unassessed_findings ?? 0}
              </p>

              <p>
                <strong>Human Review Required:</strong>{' '}
                {review.risk_summary?.findings_requiring_human_review ?? 0}
              </p>

              <p>
                <strong>Overall Status:</strong>{' '}
                {review.risk_summary?.overall_status || 'Not available'}
              </p>

              <h3>Risk Level Distribution</h3>

              {Object.entries(
                review.risk_summary?.risk_level_counts || {}
              ).map(([level, count]) => (
                <p key={level}>
                  <strong>{level}:</strong> {count}
                </p>
              ))}

              <p>
                <strong>Uncertainty:</strong>{' '}
                {String(review.risk_summary?.uncertainty ?? true)}
              </p>
            </div>

            <ResultList
              title="Contract Risk Findings"
              items={review.deviation_results}
            />
          </>
        )}

        {/* Obligation Management */}
        {active === 'Obligation Management' && (
          <>
            <div className="review-results">
              <h3>Obligation Lifecycle Summary</h3>

              <h2>
                {review.obligation_summary?.total_obligations ?? 0}
                {' '}Total Obligations
              </h2>

              <p>
                <strong>Pending:</strong>{' '}
                {review.obligation_summary?.pending ?? 0}
              </p>

              <p>
                <strong>In Progress:</strong>{' '}
                {review.obligation_summary?.in_progress ?? 0}
              </p>

              <p>
                <strong>Completed:</strong>{' '}
                {review.obligation_summary?.completed ?? 0}
              </p>

              <p>
                <strong>Overdue:</strong>{' '}
                {review.obligation_summary?.overdue ?? 0}
              </p>

              <p>
                <strong>Needs Review:</strong>{' '}
                {review.obligation_summary?.needs_review ?? 0}
              </p>

              <p>
                <strong>Completion:</strong>{' '}
                {review.obligation_summary?.completion_percentage ?? 0}%
              </p>

              <p>
                <strong>Human Review Required:</strong>{' '}
                {String(
                  review.obligation_summary?.requires_human_review ?? true
                )}
              </p>
            </div>

            <ResultList
              title="Extracted Contract Obligations"
              items={review.obligations}
            />
          </>
        )}

        {/* Deadline Intelligence */}
        {active === 'Deadline Intelligence' && (
          <>
            <div className="review-results">
              <h3>Deadline Intelligence Overview</h3>

              <p>
                <strong>Extracted Obligations:</strong>{' '}
                {review.obligations?.length ?? 0}
              </p>

              <p>
                Deadline dates and notice windows are shown using the
                actual extracted obligation records below.
              </p>

              <p>
                <strong>Lifecycle Status:</strong>{' '}
                {review.obligation_summary?.total_obligations ?? 0}
                {' '}obligations tracked
              </p>
            </div>

            <ResultList
              title="Obligation and Deadline Evidence"
              items={review.obligations}
            />

            <ResultList
              title="Contract Clauses Containing Date Evidence"
              items={review.clauses}
            />
          </>
        )}

        {/* Human Review */}
        {active === 'Human Review' && (
          <>
            <div className="review-results">
              <h3>Human Review Information</h3>

              <p>
                <strong>Workflow Status:</strong>{' '}
                {review.workflow_status || 'Not available'}
              </p>

              <p>
                <strong>Validation:</strong>{' '}
                {review.validation_status || 'Not available'}
              </p>

              <p>
                <strong>Decision:</strong>{' '}
                {review.human_decision || 'Awaiting decision'}
              </p>

              <p>
                <strong>Reviewer:</strong>{' '}
                {review.reviewer_id || review.reviewer || 'Not assigned'}
              </p>

              <p>
                <strong>Reviewer Comments:</strong>{' '}
                {review.reviewer_comments || 'None'}
              </p>

              <p>
                <strong>Review Pending:</strong>{' '}
                {String(review.pending ?? false)}
              </p>
            </div>

            {review.pending && !review.human_decision && (
              <>
                <h3>Reviewer Decision</h3>

                <p className="panel-description">
                  Review the extracted evidence before making a decision.
                  Rejection and requested changes require comments.
                </p>

                <div className="decision-actions">
                  <button
                    className="approve-button"
                    onClick={() => submitDecision('APPROVED')}
                    disabled={loading}
                  >
                    Approve
                  </button>

                  <button
                    className="reject-button"
                    onClick={() => submitDecision('REJECTED')}
                    disabled={loading}
                  >
                    Reject
                  </button>

                  <button
                    className="changes-button"
                    onClick={() => submitDecision('CHANGES_REQUESTED')}
                    disabled={loading}
                  >
                    Request Changes
                  </button>
                </div>
              </>
            )}

            {review.final_report &&
            Object.keys(review.final_report).length > 0 && (
              <FinalReport report={review.final_report} />
          )}
          </>
        )}
      </>
    )}

    <button
      className="secondary-button"
      onClick={() => setActive('Overview')}
    >
      Return to Overview
      <ArrowUpRight size={17} />
    </button>

  </section>
)}
          </div>
        </main>
      </div>
    )
}

export default App