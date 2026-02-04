import React, {useEffect, useState} from "react";
import api from "../api";
import AddMealForm from './AddMealForm';

const MealList = () => {
    const [meals, setMeals] = useState([]);

    const fetchMeals = async () => {
        try{
            const response = await api.get('/meals');
            setMeals(response.data.meals);
        } catch (error) {
            console.error('Error fetching meals', error);
        }
    };

    const addMeal = async (mealName) => {
        try {
            await api.post('/meals', {name: mealName});
            fetchMeals();
        } catch (error) {
            console.error('Error Adding Meal', error);
        }
    }
}