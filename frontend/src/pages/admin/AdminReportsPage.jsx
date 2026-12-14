import { Download } from 'lucide-react';
import { useEffect, useState } from 'react';
import { adminApi } from '../../api/adminApi';
import {
  Badge,
  Button,
  Card,
  ErrorMessage,
  LoadingSpinner,
} from '../../components/common';
import { PageHeader } from '../../components/layout';

export default function AdminReportsPage() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    adminApi
      .getAuditLogs()
      .then((data) => setLogs(Array.isArray(data) ? data : []))
      .catch((err) => setError(err.message || 'Failed to load audit logs.'))
      .finally(() => setLoading(false));
  }, []);

  const handleDownloadCsv = async () => {
    try {
      const blob = await adminApi.exportSalesCsv();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'sales_report.csv';
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(err.message || 'Failed to export CSV.');
    }
  };

  return (
    <div>
      <PageHeader
        title="Reports & Audit Logs"
        subtitle="Export sales reports and inspect immutable administrative audit logs."
        actions={
          <Button variant="primary" size="sm" onClick={handleDownloadCsv}>
            <Download className="h-4 w-4" aria-hidden="true" />
            Export Sales CSV
          </Button>
        }
      />

      {error && <ErrorMessage message={error} className="mb-6" />}

      {loading ? (
        <LoadingSpinner label="Loading audit logs..." />
      ) : (
        <Card padding="p-0" className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-[#E2E8F0] bg-slate-50 text-xs uppercase text-[#64748B]">
              <tr>
                <th className="px-4 py-3">Action</th>
                <th className="px-4 py-3">Entity</th>
                <th className="px-4 py-3">Details</th>
                <th className="px-4 py-3">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0]">
              {logs.map((log) => (
                <tr key={log.id}>
                  <td className="px-4 py-3">
                    <Badge variant="neutral">{log.action}</Badge>
                  </td>
                  <td className="px-4 py-3 text-[#0F172A]">
                    {log.entity_type}
                  </td>
                  <td className="px-4 py-3 text-[#64748B]">{log.details}</td>
                  <td className="px-4 py-3 text-xs text-[#64748B]">
                    {new Date(log.created_at).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </div>
  );
}
