/**
 * Comprehensive Dashboard Page with Graphs and Animations
 * Optimized for smooth performance and minimal rerenders
 */
import { useEffect, useState, useMemo, useCallback, memo } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { analyticsAPI } from '../services/api';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';

const COLORS = {
  new: '#9CA3AF',
  contacted: '#3B82F6',
  follow_up_scheduled: '#FBBF24',
  qualified: '#A78BFA',
  proposal_sent: '#6366F1',
  converted: '#10B981',
  lost: '#EF4444',
};

const PRIORITY_COLORS = {
  low: '#9CA3AF',
  medium: '#FBBF24',
  high: '#EF4444',
};

const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.03,
      delayChildren: 0,
    },
  },
};

const cardVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      duration: 0.2,
      ease: [0.4, 0, 0.2, 1], // Smoother easing - no y movement to prevent jitter
    },
  },
};

// Optimized stat card variants with GPU acceleration - no scale animation to prevent jitter
const statCardVariants = {
  hidden: { 
    opacity: 0,
  },
  visible: {
    opacity: 1,
    transition: {
      duration: 0.2,
      ease: [0.4, 0, 0.2, 1], // Smoother easing
    },
  },
  hover: {
    scale: 1.02,
    y: -2,
    transition: {
      duration: 0.15,
      ease: [0.25, 0.1, 0.25, 1],
    },
  },
};

// Memoized StatCard component to prevent rerenders
const StatCard = memo(({ title, value, subtitle, icon, color, delay = 0 }) => (
  <motion.div
    variants={statCardVariants}
    initial="hidden"
    animate="visible"
    whileHover="hover"
    style={{ 
      borderLeftColor: color,
      willChange: 'transform, opacity',
    }}
    className="bg-white rounded-lg shadow-md p-6 border-l-4 motion-card"
  >
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm font-medium text-gray-600">{title}</p>
        <p className="text-3xl font-bold mt-2" style={{ color }}>
          {value}
        </p>
        {subtitle && <p className="text-xs text-gray-500 mt-1">{subtitle}</p>}
      </div>
      {icon && (
        <div className="text-4xl opacity-40" style={{ color }}>
          {icon}
        </div>
      )}
    </div>
  </motion.div>
));

StatCard.displayName = 'StatCard';

export const Dashboard = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Memoize loadStats to prevent recreation on every render
  const loadStats = useCallback(async () => {
    try {
      const response = await analyticsAPI.getDashboardStats();
      setStats(response.data);
      setError(null);
    } catch (err) {
      console.error('Failed to load stats:', err);
      setError('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadStats();
    // Refresh stats every 30 seconds
    const interval = setInterval(loadStats, 30000);
    return () => clearInterval(interval);
  }, [loadStats]);

  // Memoize all data transformations to prevent recalculation
  const chartData = useMemo(() => {
    if (!stats) return null;

    return {
      leadsOverTime: (stats.leads.over_time || []).map((item) => ({
        date: new Date(item.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
        leads: item.count,
      })),
      status: (stats.leads.by_status || [])
        .map((item) => ({
          name: item.label,
          value: item.count,
          color: COLORS[item.value] || '#9CA3AF',
        }))
        .filter(item => item.value > 0),
      source: (stats.leads.by_source || [])
        .map((item) => ({
          name: item.label,
          value: item.count,
        }))
        .filter(item => item.value > 0),
      priority: (stats.leads.by_priority || [])
        .map((item) => ({
          name: item.priority.charAt(0).toUpperCase() + item.priority.slice(1),
          value: item.count,
          color: PRIORITY_COLORS[item.priority] || '#9CA3AF',
        }))
        .filter(item => item.value > 0),
      funnel: (stats.leads.funnel || []).map((item) => ({
        name: item.status,
        value: item.count,
      })),
    };
  }, [stats]);

  // Memoize user name to prevent recalculation
  const userName = useMemo(() => {
    return user?.first_name || user?.username || 'User';
  }, [user?.first_name, user?.username]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>
    );
  }

  if (error || !stats || !chartData) {
    return (
      <div className="p-6">
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          {error || 'Failed to load dashboard data'}
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 bg-gray-50 min-h-screen">
      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        style={{ willChange: 'opacity' }}
      >
        {/* Header */}
        <motion.div variants={cardVariants} className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1">Welcome back, {userName}!</p>
        </motion.div>

        {/* Quick Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
          <StatCard
            title="Total Leads"
            value={stats.leads.total}
            subtitle={`${stats.leads.converted} converted`}
            icon="👥"
            color="#6366F1"
          />
          <StatCard
            title="Conversion Rate"
            value={`${stats.leads.conversion_rate}%`}
            subtitle={`${stats.leads.converted} of ${stats.leads.total}`}
            icon="📈"
            color="#10B981"
          />
          <StatCard
            title="Today's Leads"
            value={stats.leads.today.created}
            subtitle={`${stats.leads.today.converted} converted today`}
            icon="✨"
            color="#3B82F6"
          />
          <StatCard
            title="Conversations"
            value={stats.conversations.total}
            subtitle={`${stats.conversations.unread} unread`}
            icon="💬"
            color="#F59E0B"
          />
        </div>

        {/* Period Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
          <motion.div
            variants={cardVariants}
            className="bg-white rounded-lg shadow-md p-6 motion-card"
          >
            <h3 className="text-sm font-medium text-gray-600 mb-2">This Week</h3>
            <div className="flex items-baseline justify-between">
              <div>
                <p className="text-2xl font-bold text-gray-900">{stats.leads.this_week.created}</p>
                <p className="text-sm text-gray-500">Leads created</p>
              </div>
              <div className="text-right">
                <p className="text-2xl font-bold text-green-600">{stats.leads.this_week.converted}</p>
                <p className="text-sm text-gray-500">Converted</p>
              </div>
            </div>
          </motion.div>

          <motion.div
            variants={cardVariants}
            className="bg-white rounded-lg shadow-md p-6 motion-card"
          >
            <h3 className="text-sm font-medium text-gray-600 mb-2">This Month</h3>
            <div className="flex items-baseline justify-between">
              <div>
                <p className="text-2xl font-bold text-gray-900">{stats.leads.this_month.created}</p>
                <p className="text-sm text-gray-500">Leads created</p>
              </div>
              <div className="text-right">
                <p className="text-2xl font-bold text-green-600">{stats.leads.this_month.converted}</p>
                <p className="text-sm text-gray-500">Converted</p>
              </div>
            </div>
          </motion.div>

          <motion.div
            variants={cardVariants}
            className="bg-white rounded-lg shadow-md p-6 motion-card"
          >
            <h3 className="text-sm font-medium text-gray-600 mb-2">Quick Actions</h3>
            <div className="flex flex-col space-y-2 mt-3">
              <Link
                to="/leads/create"
                className="text-sm text-indigo-600 hover:text-indigo-800 font-medium transition-colors"
              >
                + Create New Lead
              </Link>
              <Link
                to="/leads"
                className="text-sm text-indigo-600 hover:text-indigo-800 font-medium transition-colors"
              >
                View All Leads
              </Link>
              <Link
                to="/conversations"
                className="text-sm text-indigo-600 hover:text-indigo-800 font-medium transition-colors"
              >
                View Conversations
              </Link>
            </div>
          </motion.div>
        </div>

        {/* Charts Row 1 */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Leads Over Time */}
          <motion.div
            variants={cardVariants}
            className="bg-white rounded-lg shadow-md p-6 motion-card"
          >
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Leads Over Time (Last 30 Days)</h3>
            {chartData.leadsOverTime.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={chartData.leadsOverTime}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                  <XAxis
                    dataKey="date"
                    stroke="#6B7280"
                    fontSize={12}
                    tick={{ fill: '#6B7280' }}
                  />
                  <YAxis
                    stroke="#6B7280"
                    fontSize={12}
                    tick={{ fill: '#6B7280' }}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#fff',
                      border: '1px solid #E5E7EB',
                      borderRadius: '8px',
                    }}
                  />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="leads"
                    stroke="#6366F1"
                    strokeWidth={3}
                    dot={{ fill: '#6366F1', r: 4 }}
                    activeDot={{ r: 6 }}
                    name="Leads Created"
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-[300px] text-gray-500">
                No data available for the last 30 days
              </div>
            )}
          </motion.div>

          {/* Status Distribution */}
          <motion.div
            variants={cardVariants}
            className="bg-white rounded-lg shadow-md p-6 motion-card"
          >
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Leads by Status</h3>
            {chartData.status.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={chartData.status}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                    outerRadius={100}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {chartData.status.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-[300px] text-gray-500">
                No status data available
              </div>
            )}
          </motion.div>
        </div>

        {/* Charts Row 2 */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Source Breakdown */}
          <motion.div
            variants={cardVariants}
            className="bg-white rounded-lg shadow-md p-6 motion-card"
          >
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Leads by Source</h3>
            {chartData.source.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={chartData.source}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                  <XAxis
                    dataKey="name"
                    stroke="#6B7280"
                    fontSize={12}
                    tick={{ fill: '#6B7280' }}
                    angle={-45}
                    textAnchor="end"
                    height={80}
                  />
                  <YAxis
                    stroke="#6B7280"
                    fontSize={12}
                    tick={{ fill: '#6B7280' }}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#fff',
                      border: '1px solid #E5E7EB',
                      borderRadius: '8px',
                    }}
                  />
                  <Bar dataKey="value" fill="#6366F1" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-[300px] text-gray-500">
                No source data available
              </div>
            )}
          </motion.div>

          {/* Priority Distribution */}
          <motion.div
            variants={cardVariants}
            className="bg-white rounded-lg shadow-md p-6 motion-card"
          >
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Leads by Priority</h3>
            {chartData.priority.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={chartData.priority} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                  <XAxis type="number" stroke="#6B7280" fontSize={12} tick={{ fill: '#6B7280' }} />
                  <YAxis
                    dataKey="name"
                    type="category"
                    stroke="#6B7280"
                    fontSize={12}
                    tick={{ fill: '#6B7280' }}
                    width={80}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#fff',
                      border: '1px solid #E5E7EB',
                      borderRadius: '8px',
                    }}
                  />
                  <Bar dataKey="value" radius={[0, 8, 8, 0]}>
                    {chartData.priority.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-[300px] text-gray-500">
                No priority data available
              </div>
            )}
          </motion.div>
        </div>

        {/* Conversion Funnel */}
        <motion.div
          variants={cardVariants}
          className="bg-white rounded-lg shadow-md p-6 mb-6"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Conversion Funnel</h3>
          {chartData.funnel.length > 0 ? (
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={chartData.funnel} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                <XAxis type="number" stroke="#6B7280" fontSize={12} tick={{ fill: '#6B7280' }} />
                <YAxis
                  dataKey="name"
                  type="category"
                  stroke="#6B7280"
                  fontSize={12}
                  tick={{ fill: '#6B7280' }}
                  width={150}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#fff',
                    border: '1px solid #E5E7EB',
                    borderRadius: '8px',
                  }}
                />
                <Bar dataKey="value" fill="#6366F1" radius={[0, 8, 8, 0]}>
                  {chartData.funnel.map((entry, index) => {
                    const colors = ['#6366F1', '#3B82F6', '#FBBF24', '#A78BFA', '#10B981'];
                    return <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />;
                  })}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-[400px] text-gray-500">
              No funnel data available
            </div>
          )}
        </motion.div>

        {/* Recent Leads */}
        {stats.recent_leads && stats.recent_leads.length > 0 && (
          <motion.div
            variants={cardVariants}
            className="bg-white rounded-lg shadow-md p-6 motion-card"
          >
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Recent Leads</h3>
              <Link
                to="/leads"
                className="text-sm text-indigo-600 hover:text-indigo-800 font-medium transition-colors"
              >
                View All →
              </Link>
            </div>
            <div className="space-y-3">
              {stats.recent_leads.map((lead, index) => (
                <motion.div
                  key={lead.id}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ 
                    delay: index * 0.03,
                    duration: 0.2,
                    ease: [0.4, 0, 0.2, 1],
                  }}
                  className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                >
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-indigo-100 rounded-full flex items-center justify-center">
                      <span className="text-indigo-600 font-semibold">
                        {lead.full_name.charAt(0).toUpperCase()}
                      </span>
                    </div>
                    <div>
                      <Link
                        to={`/leads/${lead.id}`}
                        className="text-sm font-medium text-gray-900 hover:text-indigo-600 transition-colors"
                      >
                        {lead.full_name}
                      </Link>
                      <p className="text-xs text-gray-500">{lead.email}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <span
                      className="px-2 py-1 text-xs font-semibold rounded-full"
                      style={{
                        backgroundColor: COLORS[lead.status] ? `${COLORS[lead.status]}20` : '#F3F4F6',
                        color: COLORS[lead.status] || '#374151',
                      }}
                    >
                      {lead.status}
                    </span>
                    <p className="text-xs text-gray-500 mt-1">
                      {new Date(lead.created_at).toLocaleDateString()}
                    </p>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        )}
      </motion.div>
    </div>
  );
};
