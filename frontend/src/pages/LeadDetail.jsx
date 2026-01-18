/**
 * Lead Detail Page - Comprehensive Lead Information
 */
import { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { leadAPI } from '../services/api';
import { useToast } from '../contexts/ToastContext';

const LEAD_STATUSES = [
  { value: 'new', label: 'New', color: 'bg-gray-100 text-gray-800' },
  { value: 'contacted', label: 'Contacted', color: 'bg-blue-100 text-blue-800' },
  { value: 'follow_up_scheduled', label: 'Follow-up Scheduled', color: 'bg-yellow-100 text-yellow-800' },
  { value: 'qualified', label: 'Qualified', color: 'bg-purple-100 text-purple-800' },
  { value: 'proposal_sent', label: 'Proposal Sent', color: 'bg-indigo-100 text-indigo-800' },
  { value: 'converted', label: 'Converted', color: 'bg-green-100 text-green-800' },
  { value: 'lost', label: 'Lost', color: 'bg-red-100 text-red-800' },
];

const LEAD_PRIORITIES = [
  { value: 'low', label: 'Low', color: 'bg-gray-100 text-gray-800' },
  { value: 'medium', label: 'Medium', color: 'bg-yellow-100 text-yellow-800' },
  { value: 'high', label: 'High', color: 'bg-red-100 text-red-800' },
];

export const LeadDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { success, error: showError } = useToast();
  const [lead, setLead] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activities, setActivities] = useState([]);
  const [notes, setNotes] = useState([]);
  const [showNoteModal, setShowNoteModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);
  const [newNote, setNewNote] = useState('');
  const [loadingActivities, setLoadingActivities] = useState(false);
  const [loadingNotes, setLoadingNotes] = useState(false);

  useEffect(() => {
    if (id) {
      loadLead();
      loadActivities();
      loadNotes();
    }
  }, [id]);

  const loadLead = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await leadAPI.getLead(id);
      setLead(response.data);
    } catch (err) {
      let errorMsg = 'Failed to load lead';
      if (err.response?.data) {
        if (typeof err.response.data.error === 'string') {
          errorMsg = err.response.data.error;
        } else if (err.response.data.detail) {
          errorMsg = err.response.data.detail;
        } else if (err.response.data.message) {
          errorMsg = err.response.data.message;
        } else if (err.response.status === 403) {
          errorMsg = 'You do not have permission to view this lead';
        } else if (err.response.status === 404) {
          errorMsg = 'Lead not found';
        }
      } else if (err.message) {
        errorMsg = err.message;
      }
      setError(errorMsg);
      console.error('Failed to load lead:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadActivities = async () => {
    try {
      setLoadingActivities(true);
      const response = await leadAPI.getActivities(id);
      setActivities(response.data || []);
    } catch (err) {
      console.error('Failed to load activities:', err);
      // If 403, user doesn't have permission, just show empty
      if (err.response?.status === 403) {
        setActivities([]);
      } else {
        setActivities([]);
      }
    } finally {
      setLoadingActivities(false);
    }
  };

  const loadNotes = async () => {
    try {
      setLoadingNotes(true);
      const response = await leadAPI.getNotes(id);
      // Handle both array and paginated response
      const notesData = response.data?.results || response.data || [];
      setNotes(Array.isArray(notesData) ? notesData : []);
    } catch (err) {
      console.error('Failed to load notes:', err);
      // If 404, endpoint might not exist, just show empty
      if (err.response?.status === 404) {
        setNotes([]);
      } else {
        setNotes([]);
      }
    } finally {
      setLoadingNotes(false);
    }
  };

  const handleAddNote = async () => {
    if (!newNote.trim()) return;
    try {
      await leadAPI.createNote(id, { note: newNote });
      success('Note added successfully!');
      setNewNote('');
      setShowNoteModal(false);
      loadNotes();
    } catch (err) {
      const errorMsg = err.response?.data?.error || err.message || 'Failed to add note';
      showError(errorMsg);
    }
  };

  const handleStatusChange = async (newStatus) => {
    try {
      await leadAPI.updateStatus(id, newStatus);
      const statusLabel = LEAD_STATUSES.find(s => s.value === newStatus)?.label || newStatus;
      success(`Lead status updated to ${statusLabel}`);
      loadLead();
      loadActivities();
    } catch (err) {
      const errorMsg = err.response?.data?.error || err.message || 'Failed to update status';
      showError(errorMsg);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm('Are you sure you want to delete this lead?')) return;
    try {
      await leadAPI.deleteLead(id);
      success('Lead deleted successfully!');
      navigate('/leads');
    } catch (err) {
      const errorMsg = err.response?.data?.error || err.message || 'Failed to delete lead';
      showError(errorMsg);
    }
  };

  if (loading) {
    return (
      <div className="p-6">
        <div className="flex items-center justify-center h-64">
          <div className="text-gray-500">Loading lead details...</div>
        </div>
      </div>
    );
  }

  if (error || !lead) {
    const errorMessage = typeof error === 'string' ? error : (error?.message || 'Lead not found');
    return (
      <div className="p-6">
        <div className="mb-4">
          <Link to="/leads" className="text-indigo-600 hover:text-indigo-900">
            ← Back to Leads
          </Link>
        </div>
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          {errorMessage}
        </div>
      </div>
    );
  }

  const statusInfo = LEAD_STATUSES.find(s => s.value === lead.status);
  const priorityInfo = LEAD_PRIORITIES.find(p => p.value === lead.priority);

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-6">
        <Link to="/leads" className="text-indigo-600 hover:text-indigo-900 mb-4 inline-block">
          ← Back to Leads
        </Link>
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{lead.full_name}</h1>
            <p className="text-gray-500 mt-1">{lead.email}</p>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={() => setShowEditModal(true)}
              className="bg-indigo-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-indigo-700 flex items-center gap-2"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
              </svg>
              Edit
            </button>
            <button
              onClick={handleDelete}
              className="bg-red-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-red-700 flex items-center gap-2"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
              </svg>
              Delete
            </button>
          </div>
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Main Info */}
        <div className="lg:col-span-2 space-y-6">
          {/* Basic Information */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Basic Information</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium text-gray-500 mb-1">Full Name</label>
                <p className="text-gray-900 font-medium">{lead.full_name}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-500 mb-1">Email</label>
                <p className="text-gray-900">{lead.email}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-500 mb-1">Phone</label>
                <p className="text-gray-900">{lead.phone || '-'}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-500 mb-1">Source</label>
                <p className="text-gray-900">{lead.source_display || lead.source}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-500 mb-1">Status</label>
                <div className="mt-1">
                  <select
                    value={lead.status}
                    onChange={(e) => handleStatusChange(e.target.value)}
                    className={`px-3 py-1 text-sm font-semibold rounded-full border-0 ${statusInfo?.color || 'bg-gray-100 text-gray-800'}`}
                  >
                    {LEAD_STATUSES.map(status => (
                      <option key={status.value} value={status.value}>{status.label}</option>
                    ))}
                  </select>
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-500 mb-1">Priority</label>
                <span className={`px-3 py-1 text-sm font-semibold rounded-full ${priorityInfo?.color || 'bg-gray-100 text-gray-800'}`}>
                  {priorityInfo?.label || lead.priority}
                </span>
              </div>
              {lead.campaign_id && (
                <div>
                  <label className="block text-sm font-medium text-gray-500 mb-1">Campaign ID</label>
                  <p className="text-gray-900">{lead.campaign_id}</p>
                </div>
              )}
              {lead.ad_id && (
                <div>
                  <label className="block text-sm font-medium text-gray-500 mb-1">Ad ID</label>
                  <p className="text-gray-900">{lead.ad_id}</p>
                </div>
              )}
            </div>
            {lead.notes && (
              <div className="mt-6">
                <label className="block text-sm font-medium text-gray-500 mb-1">Notes</label>
                <p className="text-gray-900 whitespace-pre-wrap">{lead.notes}</p>
              </div>
            )}
            {lead.tags && lead.tags.length > 0 && (
              <div className="mt-6">
                <label className="block text-sm font-medium text-gray-500 mb-2">Tags</label>
                <div className="flex flex-wrap gap-2">
                  {lead.tags.map((tag, index) => (
                    <span key={index} className="px-3 py-1 bg-indigo-100 text-indigo-800 rounded-full text-sm">
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Timeline / Activities */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Activity Timeline</h2>
            {loadingActivities ? (
              <div className="text-center text-gray-500 py-8">Loading activities...</div>
            ) : activities.length === 0 ? (
              <div className="text-center text-gray-500 py-8">No activities yet</div>
            ) : (
              <div className="space-y-4">
                {activities.map((activity) => (
                  <div key={activity.id} className="flex items-start space-x-4">
                    <div className="flex-shrink-0">
                      <div className="h-2 w-2 bg-indigo-500 rounded-full mt-2"></div>
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-gray-900">{activity.description}</p>
                      <p className="text-xs text-gray-500 mt-1">
                        {new Date(activity.created_at).toLocaleString()}
                        {activity.user_detail && ` by ${activity.user_detail.username}`}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right Column - Sidebar */}
        <div className="space-y-6">
          {/* Quick Info */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Quick Info</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-500 mb-1">Created</label>
                <p className="text-sm text-gray-900">
                  {new Date(lead.created_at).toLocaleDateString()}
                </p>
                <p className="text-xs text-gray-500">
                  {new Date(lead.created_at).toLocaleTimeString()}
                </p>
              </div>
              {lead.last_contacted_at && (
                <div>
                  <label className="block text-sm font-medium text-gray-500 mb-1">Last Contacted</label>
                  <p className="text-sm text-gray-900">
                    {new Date(lead.last_contacted_at).toLocaleDateString()}
                  </p>
                </div>
              )}
              {lead.converted_at && (
                <div>
                  <label className="block text-sm font-medium text-gray-500 mb-1">Converted</label>
                  <p className="text-sm text-gray-900">
                    {new Date(lead.converted_at).toLocaleDateString()}
                  </p>
                </div>
              )}
              {lead.assigned_to_detail && (
                <div>
                  <label className="block text-sm font-medium text-gray-500 mb-1">Assigned To</label>
                  <p className="text-sm text-gray-900">{lead.assigned_to_detail.username}</p>
                </div>
              )}
            </div>
          </div>

          {/* Notes Section */}
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-xl font-semibold text-gray-900">Notes</h2>
              <button
                onClick={() => setShowNoteModal(true)}
                className="bg-indigo-600 text-white px-3 py-1 rounded text-sm hover:bg-indigo-700 flex items-center gap-1"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
                Add Note
              </button>
            </div>
            {loadingNotes ? (
              <div className="text-center text-gray-500 py-4">Loading notes...</div>
            ) : notes.length === 0 ? (
              <div className="text-center text-gray-500 py-4">No notes yet</div>
            ) : (
              <div className="space-y-4 max-h-96 overflow-y-auto">
                {notes.map((note) => (
                  <div key={note.id} className="border-l-2 border-gray-300 pl-4 py-2">
                    <p className="text-sm text-gray-900 whitespace-pre-wrap">{note.note}</p>
                    <p className="text-xs text-gray-500 mt-1">
                      {new Date(note.created_at).toLocaleString()}
                      {note.user_detail && ` by ${note.user_detail.username}`}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Add Note Modal */}
      {showNoteModal && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-96 shadow-xl">
            <h3 className="text-lg font-bold mb-4">Add Note</h3>
            <textarea
              value={newNote}
              onChange={(e) => setNewNote(e.target.value)}
              rows="4"
              className="w-full border border-gray-300 rounded-md p-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              placeholder="Enter note..."
            />
            <div className="flex justify-end space-x-3 mt-4">
              <button
                onClick={() => {
                  setShowNoteModal(false);
                  setNewNote('');
                }}
                className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                onClick={handleAddNote}
                className="px-4 py-2 bg-indigo-600 text-white rounded-md text-sm font-medium hover:bg-indigo-700"
              >
                Add Note
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Edit Modal */}
      {showEditModal && (
        <EditLeadModal
          lead={lead}
          onClose={() => setShowEditModal(false)}
          onSave={async (formData) => {
            await leadAPI.updateLead(id, formData);
            success('Lead updated successfully!');
            setShowEditModal(false);
            loadLead();
            loadActivities();
          }}
        />
      )}
    </div>
  );
};

// Edit Lead Modal Component
const EditLeadModal = ({ lead, onClose, onSave }) => {
  const { error: showError } = useToast();
  const [formData, setFormData] = useState({
    full_name: lead?.full_name || '',
    email: lead?.email || '',
    phone: lead?.phone || '',
    source: lead?.source || 'manual',
    status: lead?.status || 'new',
    priority: lead?.priority || 'medium',
    campaign_id: lead?.campaign_id || '',
    ad_id: lead?.ad_id || '',
    notes: lead?.notes || '',
    tags: lead?.tags?.join(', ') || '',
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const submitData = {
        ...formData,
        tags: formData.tags ? formData.tags.split(',').map(t => t.trim()).filter(t => t) : [],
      };
      await onSave(submitData);
    } catch (err) {
      const errorMsg = err.response?.data?.error || err.message || 'Failed to update lead';
      showError(errorMsg);
    }
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 flex items-center justify-center z-50 overflow-y-auto">
      <div className="bg-white rounded-lg p-6 w-full max-w-2xl my-8 shadow-xl">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-xl font-bold text-gray-900">Edit Lead</h3>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 text-2xl">
            ×
          </button>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Full Name *</label>
              <input
                type="text"
                required
                value={formData.full_name}
                onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email *</label>
              <input
                type="email"
                required
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Phone</label>
              <input
                type="tel"
                value={formData.phone}
                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Source</label>
              <select
                value={formData.source}
                onChange={(e) => setFormData({ ...formData, source: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                {[
                  { value: 'website_form', label: 'Website Form' },
                  { value: 'facebook_ads', label: 'Facebook Ads' },
                  { value: 'instagram_ads', label: 'Instagram Ads' },
                  { value: 'facebook_dm', label: 'Facebook DM' },
                  { value: 'instagram_dm', label: 'Instagram DM' },
                  { value: 'manual', label: 'Manual' },
                  { value: 'csv_import', label: 'CSV Import' },
                ].map(source => (
                  <option key={source.value} value={source.value}>{source.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
              <select
                value={formData.status}
                onChange={(e) => setFormData({ ...formData, status: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                {LEAD_STATUSES.map(status => (
                  <option key={status.value} value={status.value}>{status.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Priority</label>
              <select
                value={formData.priority}
                onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                {LEAD_PRIORITIES.map(priority => (
                  <option key={priority.value} value={priority.value}>{priority.label}</option>
                ))}
              </select>
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Tags (comma-separated)</label>
            <input
              type="text"
              value={formData.tags}
              onChange={(e) => setFormData({ ...formData, tags: e.target.value })}
              placeholder="tag1, tag2, tag3"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Notes</label>
            <textarea
              value={formData.notes}
              onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
              rows="4"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
          <div className="flex justify-end space-x-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 bg-indigo-600 text-white rounded-md text-sm font-medium hover:bg-indigo-700"
            >
              Update Lead
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
