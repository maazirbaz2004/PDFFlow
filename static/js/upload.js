document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const previewContainer = document.getElementById('preview-container');
    const imageGrid = document.getElementById('image-grid');
    const uploadForm = document.getElementById('upload-form');
    const loadingState = document.getElementById('loading-state');

    let fileStore = new DataTransfer();

    dropZone.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', (e) => {
        addFilesToStore(e.target.files);
    });

    // Drag & Drop Handlers
    ['dragenter', 'dragover'].forEach(name => {
        dropZone.addEventListener(name, (e) => {
            e.preventDefault();
            dropZone.classList.add('drop-zone-active');
        });
    });

    ['dragleave', 'drop'].forEach(name => {
        dropZone.addEventListener(name, (e) => {
            e.preventDefault();
            dropZone.classList.remove('drop-zone-active');
        });
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        addFilesToStore(e.dataTransfer.files);
    });

    function addFilesToStore(newFiles) {
        if (newFiles.length === 0) return;

        [...newFiles].forEach(file => {
            // Updated Check: Allow images for 'Image to PDF' and PDFs for 'Merge/Split'
            const isImage = file.type.startsWith('image/');
            const isPdf = file.type === 'application/pdf';

            if (isImage || isPdf) {
                fileStore.items.add(file);
            }
        });

        fileInput.files = fileStore.files;
        renderPreview();
    }

    function renderPreview() {
        const files = fileStore.files;
        if (files.length > 0) {
            previewContainer.classList.remove('hidden');
            imageGrid.innerHTML = '';

            [...files].forEach((file, index) => {
                const isPdf = file.type === 'application/pdf';
                const card = document.createElement('div');
                card.className = "relative group aspect-square rounded-xl overflow-hidden border border-slate-200 bg-white shadow-sm hover:shadow-md transition-all animate-in fade-in slide-in-from-bottom-2 duration-300";
                
                let previewContent = '';
                if (isPdf) {
                    // Show a PDF Icon since we can't easily generate thumbnails for PDF pages in JS
                    previewContent = `
                        <div class="w-full h-full flex flex-col items-center justify-center bg-slate-50">
                            <svg class="w-10 h-10 text-red-500" fill="currentColor" viewBox="0 0 20 20"><path d="M4 4a2 2 0 012-2h4.586A1 1 0 0111.293 2.707l5.414 5.414A1 1 0 0117 8.828V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4z"></path></svg>
                            <span class="text-[10px] mt-2 font-bold text-slate-400 uppercase tracking-tighter">PDF Document</span>
                        </div>`;
                } else {
                    const imgUrl = URL.createObjectURL(file);
                    previewContent = `<img src="${imgUrl}" class="w-full h-full object-cover" onload="URL.revokeObjectURL('${imgUrl}')">`;
                }

                card.innerHTML = `
                    ${previewContent}
                    <div class="absolute inset-0 bg-slate-900/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-end p-2">
                        <p class="text-[10px] text-white truncate w-full font-medium bg-black/20 backdrop-blur-sm rounded px-1">
                            ${file.name}
                        </p>
                    </div>
                    <button type="button" onclick="removeFile(${index})" class="absolute top-1 right-1 bg-red-500 text-white p-1 rounded-full opacity-0 group-hover:opacity-100 transition-opacity hover:bg-red-600 shadow-sm">
                        <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path></svg>
                    </button>
                `;
                imageGrid.appendChild(card);
            });
        } else {
            previewContainer.classList.add('hidden');
        }
    }

    // Export functions to global window for HTML access
    window.removeFile = (index) => {
        const newStore = new DataTransfer();
        const files = fileStore.files;
        for (let i = 0; i < files.length; i++) {
            if (i !== index) newStore.items.add(files[i]);
        }
        fileStore = newStore;
        fileInput.files = fileStore.files;
        renderPreview();
    };

    window.resetFiles = () => {
        fileStore = new DataTransfer();
        fileInput.files = fileStore.files;
        renderPreview();
    };

    uploadForm.addEventListener('submit', (e) => {
        if (fileInput.files.length === 0) {
            e.preventDefault();
            alert("Please select files first.");
            return;
        }
        
        // 1. Get the tool name from the page's H1 tag (e.g., "PDF to Word")
        const toolHeadline = document.querySelector('h1')?.innerText || "Task";
        
        uploadForm.classList.add('hidden');
        loadingState.classList.remove('hidden');

        // 2. Logic to show "Success" state after a timeout
        setTimeout(() => {
            loadingState.innerHTML = `
                <div class="flex flex-col items-center animate-in fade-in zoom-in duration-700">
                    <div class="bg-blue-100 text-blue-600 p-4 rounded-full mb-4 shadow-sm">
                        <svg class="w-10 h-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"></path>
                        </svg>
                    </div>
                    <h3 class="text-2xl font-bold text-slate-800">${toolHeadline} Complete!</h3>
                    <p class="text-slate-500 mb-8">Your file has been processed and is downloading.</p>
                    
                    <button onclick="window.location.reload()" 
                            class="bg-slate-900 text-white px-10 py-3 rounded-xl font-bold hover:bg-slate-800 transition shadow-lg active:scale-95">
                        Process Another File
                    </button>
                </div>`;
        }, 10000); // 10 seconds simulates the backend processing time for the UI
    });
});