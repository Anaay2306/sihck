// Clear IndexedDB storage utility
import Dexie from 'dexie';

const clearOfflineStorage = async () => {
  try {
    // Delete the entire database
    await Dexie.delete('MediCareDB');
    console.log('✅ Offline storage cleared successfully');
    
    // Reload the page to reinitialize
    window.location.reload();
  } catch (error) {
    console.error('❌ Failed to clear offline storage:', error);
  }
};

// Add to window for easy access from console
window.clearOfflineStorage = clearOfflineStorage;

export default clearOfflineStorage;
