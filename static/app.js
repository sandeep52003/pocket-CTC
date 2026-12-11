const $ = id => document.getElementById(id);
let breakupChart, deductChart, meta;
const money = n => new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(Number(n||0));
async function init(){
  meta=await (await fetch('/api/metadata')).json();
  $('fy').textContent=meta.financial_year+' · New regime';
  $('state').innerHTML=meta.states.map(s=>`<option>${s}</option>`).join('');
  $('state').value='Karnataka'; updateCities();
  $('state').addEventListener('change',updateCities);
  $('salary-form').addEventListener('submit',async e=>{e.preventDefault();await runCalc()});
  await runCalc();
}
function updateCities(){
 const state=$('state').value, cities=meta.cities[state]||[];
 $('city').innerHTML=(cities.length?cities:['Other / not listed']).map(c=>`<option>${c}</option>`).join('');
}
function row(label,value){return `<div class="line"><span>${label}</span><b>${money(value)}</b></div>`}
async function runCalc(){
 const payload={ctc_lpa:$('ctc').value,basic_percent:$('basic').value,state:$('state').value,city:$('city').value,pf_mode:$('pf').value,include_gratuity:$('gratuity').checked,standard_deduction:$('standard').checked};
 const response=await fetch('/api/calculate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
 const data=await response.json();
 if(!response.ok){alert(data.detail||'Unable to calculate');return}
 $('monthly').textContent=money(data.monthly_take_home);
 $('annual').textContent='Annual take-home: '+money(data.annual_take_home);
 $('gross').textContent=money(data.monthly_gross);
 $('deductions').textContent=money(data.monthly_deductions);
 $('tax').textContent=money(data.income_tax.total_tax);
 $('breakdown').innerHTML=[
  row('Annual CTC',data.ctc_annual),row('Gross salary',data.gross_salary_annual),
  row('Employer PF',data.employer_pf_annual),row('Gratuity',data.gratuity_annual),
  row('Employee PF',data.employee_pf_annual),row('Professional tax',data.professional_tax_annual),
  row('Income tax incl. cess',data.income_tax.total_tax),row('Annual take-home',data.annual_take_home)
 ].join('');
 $('taxdetail').innerHTML=[
  row('Taxable income',data.taxable_income),row('Basic income tax',data.income_tax.basic_tax),
  row('Surcharge',data.income_tax.surcharge),row('Health & education cess',data.income_tax.cess),
  row('Professional tax / month',data.professional_tax_monthly)
 ].join('');
 const b=[Number(data.annual_take_home),Number(data.employee_pf_annual),Number(data.professional_tax_annual),Number(data.income_tax.total_tax)];
 if(breakupChart)breakupChart.destroy();
 if(deductChart)deductChart.destroy();
 breakupChart=new Chart($('breakup'),{type:'doughnut',data:{labels:['Take-home','Employee PF','Professional tax','Income tax'],datasets:[{data:b,borderWidth:0}]},options:{plugins:{legend:{position:'bottom',labels:{boxWidth:9,font:{size:9}}}}}});
 deductChart=new Chart($('deduct'),{type:'bar',data:{labels:['Employee PF','Prof. tax','Income tax'],datasets:[{data:[Number(data.employee_pf_annual)/12,Number(data.professional_tax_annual)/12,Number(data.income_tax.total_tax)/12],borderRadius:5}]},options:{indexAxis:'y',plugins:{legend:{display:false}},scales:{x:{beginAtZero:true,ticks:{callback:v=>'₹'+v}}}}});
}
init().catch(e=>console.error(e));
