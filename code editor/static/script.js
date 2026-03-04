let editor;

require.config({
paths: {
'vs':'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.44.0/min/vs'
}
});

require(['vs/editor/editor.main'], function(){

editor = monaco.editor.create(document.getElementById('editor'),{

value:'print("Hello AI Editor")',

language:'python',

theme:'vs-dark',

automaticLayout:true

});

});

function runCode(){

fetch("/run",{

method:"POST",

headers:{
"Content-Type":"application/json"
},

body:JSON.stringify({

code:editor.getValue(),

language:document.getElementById("language").value

})

})
.then(res=>res.json())
.then(data=>{
document.getElementById("output").textContent=data.output;
})

}

function saveCode(){

fetch("/save",{

method:"POST",

headers:{
"Content-Type":"application/json"
},

body:JSON.stringify({

code:editor.getValue(),

language:document.getElementById("language").value

})

})

.then(()=>{
alert("Saved");
})

}

function analyzeAI(){

document.getElementById("ai").textContent="Analyzing...";

fetch("/ai",{

method:"POST",

headers:{
"Content-Type":"application/json"
},

body:JSON.stringify({

code:editor.getValue()

})

})

.then(res=>res.json())
.then(data=>{

document.getElementById("ai").textContent=data.result;

})

}

function logout(){

window.location="/logout";

}