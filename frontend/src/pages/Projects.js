import React, { useEffect, useState } from 'react';
import { Card, CardContent } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import { projectsAPI } from '../lib/api';
import { formatDate } from '../lib/utils';
import { FolderPlus } from 'lucide-react';
import { toast } from 'sonner';

const Projects = () => {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProjects();
  }, []);

  const fetchProjects = async () => {
    try {
      const response = await projectsAPI.getAll();
      setProjects(response.data);
    } catch (error) {
      toast.error('Failed to fetch projects');
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading...</div>;

  return (
    <div className="space-y-6" data-testid="projects-page">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Projects</h1>
          <p className="text-muted-foreground">Manage your real estate projects</p>
        </div>
        <Button data-testid="add-project-btn">
          <FolderPlus size={18} />
          Add Project
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {projects.map((project) => (
          <Card key={project.id} data-testid={`project-card-${project.id}`}>
            <CardContent className="p-6">
              <div className="flex items-start justify-between mb-3">
                <h3 className="text-xl font-bold">{project.name}</h3>
                <Badge status={project.status}>{project.status}</Badge>
              </div>
              <p className="text-sm text-muted-foreground mb-3">{project.description}</p>
              <p className="text-xs text-muted-foreground">Created {formatDate(project.created_at)}</p>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};

export default Projects;
