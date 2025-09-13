import { useState, useCallback } from "preact/hooks";
import { JSX } from "preact";
import backendFetcher from "@/utils/backendFetcher";

interface YAMLFile {
  id: string;
  name: string;
  file: File;
  size: string;
}

export default function RulesPage() {
  const [files, setFiles] = useState<YAMLFile[]>([]);
  const [dragActive, setDragActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<string>("");

  const handleDrag = useCallback((e: JSX.TargetedDragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e: JSX.TargetedDragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    const droppedFiles = Array.from(e.dataTransfer!.files);
    handleFiles(droppedFiles);
  }, []);

  const handleFileInput = (e: JSX.TargetedEvent<HTMLInputElement>) => {
    const target = e.target as HTMLInputElement;
    if (target.files) {
      const selectedFiles = Array.from(target.files);
      handleFiles(selectedFiles);
    }
  };

  const handleFiles = (fileList: File[]) => {
    const yamlFiles = fileList.filter(
      (file) => file.name.endsWith(".yml") || file.name.endsWith(".yaml")
    );

    const newFiles: YAMLFile[] = yamlFiles.map((file) => ({
      id: crypto.randomUUID(),
      name: file.name,
      file: file,
      size: formatFileSize(file.size),
    }));

    setFiles((prev) => [...prev, ...newFiles]);
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return "0 Bytes";
    const k = 1024;
    const sizes = ["Bytes", "KB", "MB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
  };

  const removeFile = (id: string) => {
    setFiles((prev) => prev.filter((file) => file.id !== id));
  };

  const clearAllFiles = () => {
    setFiles([]);
    setResult("");
  };

  const uploadFiles = async () => {
    if (files.length === 0) return;

    setLoading(true);
    setResult("");

    try {
      const formData = new FormData();
      files.forEach((yamlFile) => {
        formData.append("files", yamlFile.file);
      });

      const res = await backendFetcher("/rules/load", {
        method: "POST",
        body: formData,
      });

      setResult(res);
    } catch (error) {
      setResult(
        `Error: ${error instanceof Error ? error.message : "Upload failed"}`
      );
    } finally {
      setLoading(false);
      setFiles([]);
    }
  };

  return (
    <div className="container mx-auto p-6 max-w-6xl">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">YAML Rules Manager</h1>
        <p className="text-base-content/70">
          Upload and manage multiple YAML configuration files
        </p>
      </div>

      {/* Upload Area */}
      <div className="card bg-base-100 shadow-xl mb-6">
        <div className="card-body">
          <div
            className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
              dragActive
                ? "border-primary bg-primary/10"
                : "border-base-300 hover:border-primary/50"
            }`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
          >
            <div className="flex flex-col items-center space-y-4">
              <svg
                className="w-12 h-12 text-base-content/50"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                />
              </svg>
              <div>
                <h3 className="text-lg font-semibold mb-2">
                  Drop YAML files here
                </h3>
                <p className="text-base-content/70 mb-4">or click to browse</p>
                <input
                  type="file"
                  multiple
                  accept=".yml,.yaml"
                  onChange={handleFileInput}
                  className="file-input file-input-bordered file-input-primary w-full max-w-xs"
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Files List */}
      {files.length > 0 && (
        <div className="card bg-base-100 shadow-xl mb-6">
          <div className="card-body">
            <div className="flex justify-between items-center mb-4">
              <h2 className="card-title">Selected Files ({files.length})</h2>
              <button onClick={clearAllFiles} className="btn btn-error btn-sm">
                Clear All
              </button>
            </div>

            <div className="space-y-2">
              {files.map((file) => (
                <div
                  key={file.id}
                  className="flex items-center justify-between p-3 bg-base-200 rounded-lg"
                >
                  <div className="flex items-center space-x-3">
                    <div className="badge badge-primary">YAML</div>
                    <div>
                      <div className="font-semibold">{file.name}</div>
                      <div className="text-sm text-base-content/70">
                        {file.size}
                      </div>
                    </div>
                  </div>
                  <button
                    onClick={() => removeFile(file.id)}
                    className="btn btn-ghost btn-sm text-error"
                  >
                    Remove
                  </button>
                </div>
              ))}
            </div>

            <div className="flex justify-end mt-4">
              <button
                onClick={uploadFiles}
                disabled={loading}
                className={`btn btn-primary ${loading ? "loading" : ""}`}
              >
                {loading ? "Uploading..." : "Load Rules"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Result */}
      {Object.keys(result).length > 0 && (
        <div className="card bg-base-100 shadow-xl mb-6">
          <div className="card-body">
            <h3 className="card-title">Result</h3>
            <div className="bg-base-200 p-4 rounded-lg">
              <pre>{JSON.stringify(result, null, 2)}</pre>
            </div>
          </div>
        </div>
      )}

      {/* Empty State */}
      {files.length === 0 && (
        <div className="text-center py-12">
          <svg
            className="mx-auto h-24 w-24 text-base-content/30"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1}
              d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
            />
          </svg>
          <h3 className="mt-4 text-lg font-medium">No YAML files loaded</h3>
          <p className="mt-2 text-base-content/70">
            Upload YAML files to get started
          </p>
        </div>
      )}
    </div>
  );
}
