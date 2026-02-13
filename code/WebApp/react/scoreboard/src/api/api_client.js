import axios from 'axios'

const apiClient = axios.create({
    baseURL: 'http://rollentrainer.local:5000/',
    headers: {
        'Content-Type': 'application/json',
    },
});

export default apiClient;