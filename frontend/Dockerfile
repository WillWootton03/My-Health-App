# Install npm docker image
FROM node:current-alpine3.23

# Set current workdir to frontend for package copy
WORKDIR /frontend

# Copies all npm packages in package file, works simialir to requirements.txt
COPY package*.json ./

# runs npm 
RUN npm ci

COPY . .

EXPOSE 5173

CMD ["npm", "run", "dev"]