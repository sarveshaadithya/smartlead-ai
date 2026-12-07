import React, { useEffect, useState } from 'react';
import { analyticsService } from '../services/analyticsService';
import Loader from '../components/common/Loader';
import Notification from '../components/common/Notification';
import ModelMetrics from '../components/analytics/ModelMetrics';
import ConfusionMatrix from '../components/analytics/ConfusionMatrix';
import RocCurve from '../components/analytics/RocCurve';
import FeatureImportance from '../components/analytics/FeatureImportance';
import LeadSourceChart from '../components/dashboard/LeadSourceChart';

export default function Analytics() {
  const [evalData, setEvalData] = useState(null);
  const [overview, setOverview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function load() {
      setLoading(true);
      try {
        const [ev, ov] = await Promise.all([
          analyticsService.getModelEvaluation(),
          analyticsService.getOverview(),
        ]);
        setEvalData(ev);
        setOverview(ov);
      } catch (err) {
        setError(err.response?.data?.detail || 'Failed to load analytics.');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) return <Loader label="Loading ML analytics & SHAP explainability..." />;
  if (error) return <Notification type="error" message={error} />;

  const evaluation = evalData?.evaluation;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-900">ML Analytics & Explainability</h2>
        <p className="text-xs text-slate-500">
          Model comparison, confusion matrix, ROC curve, feature importance, and global SHAP impact
        </p>
      </div>

      {!evalData?.available ? (
        <Notification type="info" message="Train the ML pipeline first to inspect evaluation curves and SHAP explanations." />
      ) : (
        <>
          <ModelMetrics candidates={evaluation?.candidates || []} selectedModel={evaluation?.selected_model} />

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <RocCurve points={evaluation?.roc_analysis?.roc_curve || []} auc={evaluation?.roc_analysis?.roc_auc} />
            <ConfusionMatrix matrix={evaluation?.confusion_matrix?.matrix} />
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <FeatureImportance items={evalData?.feature_importance || []} title="Top 10 Global Feature Importances" />
            <FeatureImportance items={evalData?.shap_summary || []} title="Top 10 Global SHAP Impacts" />
          </div>

          <LeadSourceChart data={overview?.lead_source_performance || []} />
        </>
      )}
    </div>
  );
}
