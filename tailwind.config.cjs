const colors = require('tailwindcss/colors');
module.exports = {
  content: ['./index.html','./src/**/*.{js,jsx,ts,tsx}','./node_modules/@tremor/**/*.{js,ts,jsx,tsx}'],
  theme:{
    extend:{
      colors:{
        tremor:{brand:{faint:colors.teal[50],muted:colors.teal[200],subtle:colors.teal[400],DEFAULT:colors.teal[600],emphasis:colors.teal[700],inverted:colors.white},background:{muted:colors.slate[50],subtle:colors.slate[100],DEFAULT:colors.white,emphasis:colors.slate[800]},border:{DEFAULT:colors.slate[200]},ring:{DEFAULT:colors.slate[200]},content:{subtle:colors.slate[400],DEFAULT:colors.slate[500],emphasis:colors.slate[700],strong:colors.slate[900],inverted:colors.white}},
        'dark-tremor':{brand:{faint:'#072e2a',muted:'#13544d',subtle:colors.teal[500],DEFAULT:colors.teal[400],emphasis:colors.teal[300],inverted:colors.slate[900]},background:{muted:'#10202d',subtle:'#203444',DEFAULT:'#172735',emphasis:colors.slate[200]},border:{DEFAULT:'#314755'},ring:{DEFAULT:'#314755'},content:{subtle:colors.slate[500],DEFAULT:colors.slate[400],emphasis:colors.slate[200],strong:colors.white,inverted:colors.slate[900]}}
      },
      boxShadow:{'tremor-input':'0 1px 2px rgba(15,23,42,.08)','tremor-card':'0 1px 3px rgba(15,23,42,.08)','tremor-dropdown':'0 8px 16px rgba(15,23,42,.12)'},
      borderRadius:{'tremor-small':'0.375rem','tremor-default':'0.5rem','tremor-full':'9999px'},
      fontSize:{'tremor-label':['0.75rem',{lineHeight:'1rem'}],'tremor-default':['0.875rem',{lineHeight:'1.25rem'}],'tremor-title':['1.125rem',{lineHeight:'1.75rem'}],'tremor-metric':['1.875rem',{lineHeight:'2.25rem'}]}
    }
  },
  safelist:[{pattern:/^(bg|text|border|ring|stroke|fill)-(teal|cyan|violet|indigo|amber|rose|slate|emerald|blue|gray|orange|purple)-(50|100|200|300|400|500|600|700|800|900|950)$/}],
  plugins:[]
};
