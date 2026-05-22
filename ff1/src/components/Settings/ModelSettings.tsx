import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { FiServer, FiHardDrive, FiKey, FiPlus, FiTrash2 } from 'react-icons/fi';
import { apiService } from '../../services/api';
import toast from 'react-hot-toast';

interface ModelConfig {
  id: number;
  name: string;
  provider: string;
  model_name: string;
  is_default: boolean;
  is_local: boolean;
}

interface ApiKey {
  id: number;
  key_name: string;
  provider: string;
  created_at: string;
  last_used: string | null;
}

const ModelSettings: React.FC = () => {
  const [models, setModels] = useState<ModelConfig[]>([]);
  const [apiKeys, setApiKeys] = useState<ApiKey[]>([]);
  const [showAddKey, setShowAddKey] = useState(false);
  const [showAddModel, setShowAddModel] = useState(false);
  
  const [newKey, setNewKey] = useState({
    key_name: '',
    provider: 'groq',
    api_key: '',
  });
  
  const [newModel, setNewModel] = useState({
    name: '',
    provider: 'groq',
    model_name: '',
    api_endpoint: '',
    local_path: '',
    is_default: false,
  });

  useEffect(() => {
    loadModels();
    loadApiKeys();
  }, []);

  const loadModels = async () => {
    try {
      const response = await apiService.listModelConfigs();
      setModels(response.configs);
    } catch (error) {
      toast.error('Failed to load models');
    }
  };

  const loadApiKeys = async () => {
    try {
      const response = await apiService.listApiKeys();
      setApiKeys(response.keys);
    } catch (error) {
      toast.error('Failed to load API keys');
    }
  };

  const handleAddApiKey = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiService.createApiKey(newKey);
      toast.success('API key added successfully');
      setShowAddKey(false);
      setNewKey({ key_name: '', provider: 'groq', api_key: '' });
      loadApiKeys();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to add API key');
    }
  };

  const handleDeleteApiKey = async (keyId: number) => {
    if (!confirm('Are you sure you want to delete this API key?')) return;
    
    try {
      await apiService.deleteApiKey(keyId);
      toast.success('API key deleted');
      loadApiKeys();
    } catch (error) {
      toast.error('Failed to delete API key');
    }
  };

  const handleAddModel = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiService.createModelConfig(newModel);
      toast.success('Model configuration added');
      setShowAddModel(false);
      setNewModel({
        name: '',
        provider: 'groq',
        model_name: '',
        api_endpoint: '',
        local_path: '',
        is_default: false,
      });
      loadModels();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to add model');
    }
  };

  return (
    <div className="h-full overflow-y-auto bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900 p-6">
      <div className="max-w-6xl mx-auto space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Model Settings</h1>
          <p className="text-dark-400">Configure AI models and API keys</p>
        </div>

        {/* Model Configurations */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-dark-800 rounded-xl p-6 border border-dark-700"
        >
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-white flex items-center">
              <FiServer className="mr-2" />
              Model Configurations
            </h2>
            <button
              onClick={() => setShowAddModel(!showAddModel)}
              className="px-4 py-2 bg-primary-600 hover:bg-primary-500 text-white rounded-lg flex items-center space-x-2 transition-colors"
            >
              <FiPlus />
              <span>Add Model</span>
            </button>
          </div>

          {showAddModel && (
            <form onSubmit={handleAddModel} className="mb-6 p-4 bg-dark-700 rounded-lg space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <input
                  type="text"
                  placeholder="Configuration Name"
                  value={newModel.name}
                  onChange={(e) => setNewModel({ ...newModel, name: e.target.value })}
                  className="px-4 py-2 bg-dark-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  required
                />
                <select
                  value={newModel.provider}
                  onChange={(e) => setNewModel({ ...newModel, provider: e.target.value })}
                  className="px-4 py-2 bg-dark-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="groq">Groq (Online)</option>
                  <option value="openai">OpenAI (Online)</option>
                  <option value="local">Local Model</option>
                </select>
              </div>
              
              <input
                type="text"
                placeholder="Model Name (e.g., llama-3.3-70b-versatile)"
                value={newModel.model_name}
                onChange={(e) => setNewModel({ ...newModel, model_name: e.target.value })}
                className="w-full px-4 py-2 bg-dark-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                required
              />
              
              {newModel.provider === 'local' && (
                <input
                  type="text"
                  placeholder="Local Model Path (e.g., /path/to/model.gguf)"
                  value={newModel.local_path}
                  onChange={(e) => setNewModel({ ...newModel, local_path: e.target.value })}
                  className="w-full px-4 py-2 bg-dark-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              )}
              
              <div className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  id="is_default"
                  checked={newModel.is_default}
                  onChange={(e) => setNewModel({ ...newModel, is_default: e.target.checked })}
                  className="w-4 h-4 text-primary-600 bg-dark-600 border-dark-500 rounded focus:ring-primary-500"
                />
                <label htmlFor="is_default" className="text-white">
                  Set as default model
                </label>
              </div>
              
              <div className="flex space-x-2">
                <button
                  type="submit"
                  className="px-4 py-2 bg-primary-600 hover:bg-primary-500 text-white rounded-lg transition-colors"
                >
                  Add Model
                </button>
                <button
                  type="button"
                  onClick={() => setShowAddModel(false)}
                  className="px-4 py-2 bg-dark-600 hover:bg-dark-500 text-white rounded-lg transition-colors"
                >
                  Cancel
                </button>
              </div>
            </form>
          )}

          <div className="grid gap-4">
            {models.map((model) => (
              <div
                key={model.id}
                className="p-4 bg-dark-700 rounded-lg flex items-center justify-between"
              >
                <div className="flex items-center space-x-4">
                  {model.is_local ? (
                    <FiHardDrive className="text-primary-500 text-2xl" />
                  ) : (
                    <FiServer className="text-primary-500 text-2xl" />
                  )}
                  <div>
                    <h3 className="text-white font-medium">{model.name}</h3>
                    <p className="text-dark-400 text-sm">
                      {model.provider} • {model.model_name}
                    </p>
                  </div>
                </div>
                {model.is_default && (
                  <span className="px-3 py-1 bg-primary-600 text-white text-sm rounded-full">
                    Default
                  </span>
                )}
              </div>
            ))}
          </div>
        </motion.div>

        {/* API Keys */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-dark-800 rounded-xl p-6 border border-dark-700"
        >
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-white flex items-center">
              <FiKey className="mr-2" />
              API Keys
            </h2>
            <button
              onClick={() => setShowAddKey(!showAddKey)}
              className="px-4 py-2 bg-primary-600 hover:bg-primary-500 text-white rounded-lg flex items-center space-x-2 transition-colors"
            >
              <FiPlus />
              <span>Add Key</span>
            </button>
          </div>

          {showAddKey && (
            <form onSubmit={handleAddApiKey} className="mb-6 p-4 bg-dark-700 rounded-lg space-y-4">
              <input
                type="text"
                placeholder="Key Name (e.g., My Groq Key)"
                value={newKey.key_name}
                onChange={(e) => setNewKey({ ...newKey, key_name: e.target.value })}
                className="w-full px-4 py-2 bg-dark-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                required
              />
              
              <select
                value={newKey.provider}
                onChange={(e) => setNewKey({ ...newKey, provider: e.target.value })}
                className="w-full px-4 py-2 bg-dark-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="groq">Groq</option>
                <option value="openai">OpenAI</option>
              </select>
              
              <input
                type="password"
                placeholder="API Key"
                value={newKey.api_key}
                onChange={(e) => setNewKey({ ...newKey, api_key: e.target.value })}
                className="w-full px-4 py-2 bg-dark-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                required
              />
              
              <div className="flex space-x-2">
                <button
                  type="submit"
                  className="px-4 py-2 bg-primary-600 hover:bg-primary-500 text-white rounded-lg transition-colors"
                >
                  Add Key
                </button>
                <button
                  type="button"
                  onClick={() => setShowAddKey(false)}
                  className="px-4 py-2 bg-dark-600 hover:bg-dark-500 text-white rounded-lg transition-colors"
                >
                  Cancel
                </button>
              </div>
            </form>
          )}

          <div className="grid gap-4">
            {apiKeys.map((key) => (
              <div
                key={key.id}
                className="p-4 bg-dark-700 rounded-lg flex items-center justify-between"
              >
                <div>
                  <h3 className="text-white font-medium">{key.key_name}</h3>
                  <p className="text-dark-400 text-sm">
                    {key.provider} • Added {new Date(key.created_at).toLocaleDateString()}
                  </p>
                </div>
                <button
                  onClick={() => handleDeleteApiKey(key.id)}
                  className="p-2 text-red-500 hover:bg-red-500/10 rounded-lg transition-colors"
                >
                  <FiTrash2 />
                </button>
              </div>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default ModelSettings;

// Made with Bob
