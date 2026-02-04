// Used to help react frontend connect to backed using url 
import axios, { type AxiosInstance } from "axios";

const api:AxiosInstance = axios.create({
    baseURL: "http://localhost:80"
});

export default api;