import apiClient from "./api_client";

const ResultsService = {
    getAll()
    {
        return apiClient.get('/api/resultaten')
    },
    delete: async (id) => {
        const response = await fetch(`http://rollentrainer.local:5000/api/resultaten/${id}`, {
          method: 'DELETE',
          headers: {
            'Accept': 'application/json'
          }
        });
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
      }
}

export default ResultsService;