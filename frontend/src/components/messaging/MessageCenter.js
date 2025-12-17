import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';

const MessageCenter = () => {
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [users, setUsers] = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  const [newMessage, setNewMessage] = useState({ subject: '', content: '', recipient: '' });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMessages();
    fetchUsers();
  }, []);

  const fetchMessages = async () => {
    try {
      const response = await axios.get('/api/messages/');
      setMessages(response.data);
    } catch (error) {
      console.error('Error fetching messages:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchUsers = async () => {
    try {
      // This would need a separate endpoint to get all users
      // For now, we'll use a placeholder
      const response = await axios.get('/api/users/');
      setUsers(response.data);
    } catch (error) {
      console.error('Error fetching users:', error);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    try {
      await axios.post('/api/messages/', newMessage);
      setNewMessage({ subject: '', content: '', recipient: '' });
      fetchMessages();
    } catch (error) {
      console.error('Error sending message:', error);
    }
  };

  const markAsRead = async (messageId) => {
    try {
      await axios.put(`/api/messages/${messageId}/`);
      fetchMessages();
    } catch (error) {
      console.error('Error marking message as read:', error);
    }
  };

  if (loading) return <div className="p-4">Loading messages...</div>;

  return (
    <div className="max-w-4xl mx-auto p-4">
      <h2 className="text-2xl font-bold mb-6">Messages</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Message List */}
        <div className="md:col-span-1 bg-white rounded shadow p-4">
          <h3 className="font-semibold mb-4">Conversations</h3>
          <div className="space-y-2">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`p-3 rounded cursor-pointer ${
                  message.is_read ? 'bg-gray-100' : 'bg-blue-50'
                }`}
                onClick={() => {
                  setSelectedUser(message.sender);
                  if (!message.is_read) markAsRead(message.id);
                }}
              >
                <div className="font-medium">
                  {message.sender === user.id ? message.recipient_name : message.sender_name}
                </div>
                <div className="text-sm text-gray-600">{message.subject}</div>
                <div className="text-xs text-gray-500">
                  {new Date(message.created_at).toLocaleDateString()}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Message Content */}
        <div className="md:col-span-2 bg-white rounded shadow p-4">
          {selectedUser ? (
            <div>
              <h3 className="font-semibold mb-4">
                Messages with {selectedUser}
              </h3>
              <div className="space-y-4 max-h-96 overflow-y-auto">
                {messages
                  .filter(
                    (msg) =>
                      msg.sender === selectedUser || msg.recipient === selectedUser
                  )
                  .map((message) => (
                    <div
                      key={message.id}
                      className={`p-3 rounded ${
                        message.sender === user.id
                          ? 'bg-blue-100 ml-8'
                          : 'bg-gray-100 mr-8'
                      }`}
                    >
                      <div className="font-medium">{message.subject}</div>
                      <div className="text-sm">{message.content}</div>
                      <div className="text-xs text-gray-500 mt-2">
                        {new Date(message.created_at).toLocaleString()}
                      </div>
                    </div>
                  ))}
              </div>
            </div>
          ) : (
            <div className="text-center text-gray-500 mt-8">
              Select a conversation to view messages
            </div>
          )}
        </div>
      </div>

      {/* Send New Message */}
      <div className="mt-6 bg-white rounded shadow p-4">
        <h3 className="font-semibold mb-4">Send New Message</h3>
        <form onSubmit={handleSendMessage} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">To:</label>
            <select
              value={newMessage.recipient}
              onChange={(e) => setNewMessage({ ...newMessage, recipient: e.target.value })}
              className="w-full border rounded p-2"
              required
            >
              <option value="">Select recipient</option>
              {users.map((u) => (
                <option key={u.id} value={u.id}>
                  {u.first_name} {u.last_name} ({u.role})
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Subject:</label>
            <input
              type="text"
              value={newMessage.subject}
              onChange={(e) => setNewMessage({ ...newMessage, subject: e.target.value })}
              className="w-full border rounded p-2"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Message:</label>
            <textarea
              value={newMessage.content}
              onChange={(e) => setNewMessage({ ...newMessage, content: e.target.value })}
              className="w-full border rounded p-2"
              rows={4}
              required
            />
          </div>
          <button
            type="submit"
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
          >
            Send Message
          </button>
        </form>
      </div>
    </div>
  );
};

export default MessageCenter; 