import express from 'express';
import cors from 'cors';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { dirname } from 'path';
import axios from 'axios'

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const app = express();
const PORT = process.env.PORT || 5001;

app.use(cors());
app.use(express.json());
app.use('/sprites', express.static(path.join(__dirname, '..', 'sprites')));

const encounterData = JSON.parse(
  fs.readFileSync(path.join(__dirname, 'data', 'encounters.json'), 'utf8')
);

// Endpoint to get encounter data
app.get('/api/encounters', (req, res) => {
  const encounters = Object.keys(encounterData);
  res.json(encounters);
});

// Endpoint to get specific encounter pokemon
app.get('/api/encounter/:name', (req, res) => {
  const encounterName = req.params.name;
  const starter = req.query.starter; // Get starter from query params
  let encounter = encounterData[encounterName];
  
  if (encounter) {
    // Handle rival encounters - adjust pokemon based on user's starter
    if (encounterName.includes('May/Brendan')) {
      encounter = { ...encounter };
      encounter.pokemon = getRivalPokemon(encounterName, starter);
    }
    res.json(encounter);
  } else {
    res.status(404).json({ error: 'Encounter not found' });
  }
});

// Helper function to determine rival's pokemon based on user's starter
function getRivalPokemon(encounterName, userStarter) {
  const rivalPokemonMap = {
    'Torchic': {
      starter: 'Mudkip',
      stage1: 'Marshtomp',
      stage2: 'Swampert',
      number: { starter: '258', stage1: '259', stage2: '260' }
    },
    'Treecko': {
      starter: 'Torchic',
      stage1: 'Combusken',
      stage2: 'Blaziken',
      number: { starter: '255', stage1: '256', stage2: '257' }
    },
    'Mudkip': {
      starter: 'Treecko',
      stage1: 'Grovyle',
      stage2: 'Sceptile',
      number: { starter: '252', stage1: '253', stage2: '254' }
    }
  };

  const typeMap = {
    'Mudkip': ['Water'],
    'Marshtomp': ['Water', 'Ground'],
    'Swampert': ['Water', 'Ground'],
    'Torchic': ['Fire'],
    'Combusken': ['Fire', 'Fighting'],
    'Blaziken': ['Fire', 'Fighting'],
    'Treecko': ['Grass'],
    'Grovyle': ['Grass'],
    'Sceptile': ['Grass']
  };

  if (!userStarter || !rivalPokemonMap[userStarter]) {
    // Default to Treecko if no starter selected
    userStarter = 'Treecko';
  }

  const rivalData = rivalPokemonMap[userStarter];
  let pokemonName, pokemonNumber, pokemonType;

  // Determine which evolution stage based on encounter
  if (encounterName.includes('Route 103')) {
    pokemonName = rivalData.starter;
    pokemonNumber = rivalData.number.starter;
  } else if (encounterName.includes('Route 110') || encounterName.includes('Route 119')) {
    pokemonName = rivalData.stage1;
    pokemonNumber = rivalData.number.stage1;
  } else {
    pokemonName = rivalData.stage2;
    pokemonNumber = rivalData.number.stage2;
  }

  pokemonType = typeMap[pokemonName];
  
  // Get the base pokemon list from encounters.json
  const basePokemon = encounterData[encounterName].pokemon;
  
  // Replace the "Varies" pokemon with the actual rival starter
  const rivalTeam = basePokemon.map(pokemon => {
    if (pokemon.name === 'Varies') {
      return {
        name: pokemonName,
        level: pokemon.level,
        type: pokemonType,
        number: pokemonNumber,
        image: `https://img.pokemondb.net/sprites/ruby-sapphire/normal/${pokemonName.toLowerCase()}.png`
      };
    }
    return pokemon;
  });

  return rivalTeam;
}

app.post('/api/generate-team', async (req, res) => {
  const { starter, encounter } = req.body;
  
  try {
    // 1. Forward the request parameters directly to your Python FastAPI backend
    const fastApiResponse = await axios.post('http://127.0.0.1:8000/api/generate-team', {
      starter: parseInt(starter),
      encounter: encounter
    }, {
      headers: {'Content-Type': 'application/json'}
    })

    
    // 2. Return the Python pipeline payload directly back to React
    console.log('Response: ', fastApiResponse.data)
    res.json(fastApiResponse.data)

  } catch (error) {
    console.error('Error delegating generation task to FastAPI engine:', error.message);
    res.status(500).json({ error: 'Data pipeline engine computation failure' });
  }
});

const server = app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});

// Graceful shutdown handling
process.on('SIGTERM', () => {
  console.log('SIGTERM signal received: closing HTTP server');
  server.close(() => {
    console.log('HTTP server closed');
    process.exit(0);
  });
});

process.on('SIGINT', () => {
  console.log('SIGINT signal received: closing HTTP server');
  server.close(() => {
    console.log('HTTP server closed');
    process.exit(0);
  });
});
